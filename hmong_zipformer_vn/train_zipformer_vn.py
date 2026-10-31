#!/usr/bin/env python3
"""
Fine-tune Streaming Zipformer2 Transducer ASR on Vietnamese Hmong (Chữ Mông Việt Nam).
Compatible with RTX 5070 Ti (sm_120 / PyTorch 2.11+cu128) using torchaudio.functional.rnnt_loss
and exports directly via Icefall's zipformer/export-onnx-streaming.py.
"""
import argparse
import copy
import logging
import sys
import warnings
from pathlib import Path
from shutil import copyfile
from typing import Any, Dict, List, Optional, Tuple, Union

ICE_ROOT = Path("/home/adaptive/zipformer_hmong_vn_work/icefall")
ZIP_DIR = ICE_ROOT / "egs/librispeech/ASR/zipformer"
sys.path.insert(0, str(ZIP_DIR))
sys.path.insert(0, str(ICE_ROOT))

import k2
import optim
import sentencepiece as spm
import torch
import torch.nn as nn
from asr_datamodule import LibriSpeechAsrDataModule
from decoder import Decoder
from joiner import Joiner
from lhotse import CutSet
from lhotse.cut import Cut
from lhotse.dataset.sampling.base import CutSampler
from lhotse.utils import fix_random_seed
from model import AsrModel
from optim import Eden, ScaledAdam
from scaling import ScheduledFloat
from subsampling import Conv2dSubsampling
from torch import Tensor
from torch.utils.tensorboard import SummaryWriter
from zipformer import Zipformer2

from icefall.checkpoint import load_checkpoint
from icefall.checkpoint import save_checkpoint as save_checkpoint_impl
from icefall.checkpoint import update_averaged_model
from icefall.env import get_env_info
from icefall.err import raise_grad_scale_is_too_small_error
from icefall.utils import (
    AttributeDict,
    MetricsTracker,
    create_grad_scaler,
    get_parameter_groups_with_lrs,
    setup_logger,
    str2bool,
    torch_autocast,
)


def _to_int_tuple(s: str):
    return tuple(map(int, s.split(",")))


def get_adjusted_batch_count(params: AttributeDict) -> float:
    return (
        params.batch_idx_train
        * (params.max_duration * params.world_size)
        / params.ref_duration
    ) + 100000


def set_batch_count(model: nn.Module, batch_count: float) -> None:
    for name, module in model.named_modules():
        if hasattr(module, "batch_count"):
            module.batch_count = batch_count
        if hasattr(module, "name"):
            module.name = name


def get_encoder_embed(params: AttributeDict) -> nn.Module:
    return Conv2dSubsampling(
        in_channels=params.feature_dim,
        out_channels=_to_int_tuple(params.encoder_dim)[0],
        dropout=ScheduledFloat((0.0, 0.3), (20000.0, 0.1)),
    )


def get_encoder_model(params: AttributeDict) -> nn.Module:
    return Zipformer2(
        output_downsampling_factor=2,
        downsampling_factor=_to_int_tuple(params.downsampling_factor),
        num_encoder_layers=_to_int_tuple(params.num_encoder_layers),
        encoder_dim=_to_int_tuple(params.encoder_dim),
        encoder_unmasked_dim=_to_int_tuple(params.encoder_unmasked_dim),
        query_head_dim=_to_int_tuple(params.query_head_dim),
        pos_head_dim=_to_int_tuple(params.pos_head_dim),
        value_head_dim=_to_int_tuple(params.value_head_dim),
        pos_dim=params.pos_dim,
        num_heads=_to_int_tuple(params.num_heads),
        feedforward_dim=_to_int_tuple(params.feedforward_dim),
        cnn_module_kernel=_to_int_tuple(params.cnn_module_kernel),
        dropout=ScheduledFloat((0.0, 0.3), (20000.0, 0.1)),
        warmup_batches=4000.0,
        causal=params.causal,
        chunk_size=_to_int_tuple(params.chunk_size),
        left_context_frames=_to_int_tuple(params.left_context_frames),
    )


def get_decoder_model(params: AttributeDict) -> nn.Module:
    return Decoder(
        vocab_size=params.vocab_size,
        decoder_dim=params.decoder_dim,
        blank_id=params.blank_id,
        context_size=params.context_size,
    )


def get_joiner_model(params: AttributeDict) -> nn.Module:
    return Joiner(
        encoder_dim=max(_to_int_tuple(params.encoder_dim)),
        decoder_dim=params.decoder_dim,
        joiner_dim=params.joiner_dim,
        vocab_size=params.vocab_size,
    )


def get_model(params: AttributeDict) -> nn.Module:
    encoder_embed = get_encoder_embed(params)
    encoder = get_encoder_model(params)
    decoder = get_decoder_model(params)
    joiner = get_joiner_model(params)

    return AsrModel(
        encoder_embed=encoder_embed,
        encoder=encoder,
        decoder=decoder,
        joiner=joiner,
        encoder_dim=max(_to_int_tuple(params.encoder_dim)),
        decoder_dim=params.decoder_dim,
        vocab_size=params.vocab_size,
        use_transducer=True,
        use_ctc=False,
    )


def load_pretrained_streaming_params(ckpt_path: str, model: nn.Module) -> None:
    logging.info(f"Loading pretrained streaming checkpoint from {ckpt_path}")
    checkpoint = torch.load(ckpt_path, map_location="cpu", weights_only=False)
    src_sd = checkpoint["model"]
    dst_sd = model.state_dict()

    loaded_exact = 0
    loaded_partial = 0
    for k, dst_val in dst_sd.items():
        if k in src_sd:
            src_val = src_sd[k]
            if src_val.shape == dst_val.shape:
                dst_sd[k] = src_val
                loaded_exact += 1
            elif src_val.ndim == dst_val.ndim and src_val.shape[1:] == dst_val.shape[1:]:
                # Vocab-sized layer (e.g. [500, 512] -> [300, 512]).
                # Preserve row 0 (<blk>) and initialize tokens 1..V-1 with small scaled weights.
                new_val = dst_val.clone()
                new_val[0] = src_val[0]
                dst_sd[k] = new_val
                loaded_partial += 1
                logging.info(
                    f"Transferred <blk> (row 0) for vocab parameter {k}: {src_val.shape} -> {dst_val.shape}"
                )
    model.load_state_dict(dst_sd, strict=True)
    logging.info(
        f"Loaded {loaded_exact}/{len(dst_sd)} tensors exactly and {loaded_partial} vocab tensors (<blk> preserved)."
    )


@torch.no_grad()
def greedy_search_batch(
    model: nn.Module,
    encoder_out: Tensor,
    encoder_out_lens: Tensor,
    max_sym_per_frame: int = 1,
) -> List[List[int]]:
    blank_id = model.decoder.blank_id
    context_size = model.decoder.context_size
    device = encoder_out.device
    B = encoder_out.size(0)

    # Pre-project encoder_out
    am_proj = model.joiner.encoder_proj(encoder_out)  # (B, T, joiner_dim)

    hyps: List[List[int]] = []
    for b in range(B):
        T = int(encoder_out_lens[b].item())
        hyp: List[int] = []
        decoder_input = torch.full(
            (1, context_size), fill_value=blank_id, dtype=torch.int64, device=device
        )
        decoder_out = model.decoder(decoder_input, need_pad=False)
        lm_proj = model.joiner.decoder_proj(decoder_out).squeeze(1)  # (1, joiner_dim)

        for t in range(T):
            cur_am = am_proj[b : b + 1, t]  # (1, joiner_dim)
            logits = model.joiner(cur_am, lm_proj, project_input=False)  # (1, vocab_size)
            y = int(logits.argmax(dim=-1).item())
            if y != blank_id:
                hyp.append(y)
                decoder_input = torch.cat(
                    [decoder_input[:, 1:], torch.tensor([[y]], dtype=torch.int64, device=device)],
                    dim=1,
                )
                decoder_out = model.decoder(decoder_input, need_pad=False)
                lm_proj = model.joiner.decoder_proj(decoder_out).squeeze(1)
        hyps.append(hyp)
    return hyps


def compute_loss(
    params: AttributeDict,
    model: nn.Module,
    sp: spm.SentencePieceProcessor,
    batch: dict,
    is_training: bool,
) -> Tuple[Tensor, MetricsTracker]:
    device = next(model.parameters()).device
    feature = batch["inputs"].to(device)
    supervisions = batch["supervisions"]
    feature_lens = supervisions["num_frames"].to(device)

    texts = batch["supervisions"]["text"]
    y = sp.encode(texts, out_type=int)
    y = k2.RaggedTensor(y)

    with torch.set_grad_enabled(is_training):
        losses = model(
            x=feature,
            x_lens=feature_lens,
            y=y,
            prune_range=params.prune_range,
            am_scale=params.am_scale,
            lm_scale=params.lm_scale,
        )
        simple_loss, pruned_loss = losses[:2]

        s = params.simple_loss_scale
        batch_idx_train = params.batch_idx_train
        warm_step = params.warm_step
        simple_loss_scale = (
            s
            if batch_idx_train >= warm_step
            else 1.0 - (batch_idx_train / warm_step) * (1.0 - s)
        )
        pruned_loss_scale = (
            1.0
            if batch_idx_train >= warm_step
            else 0.1 + 0.9 * (batch_idx_train / warm_step)
        )
        loss = simple_loss_scale * simple_loss + pruned_loss_scale * pruned_loss

    info = MetricsTracker()
    with warnings.catch_warnings():
        warnings.simplefilter("ignore")
        info["frames"] = (feature_lens // params.subsampling_factor).sum().item()

    info["loss"] = loss.detach().cpu().item()
    info["simple_loss"] = simple_loss.detach().cpu().item()
    info["pruned_loss"] = pruned_loss.detach().cpu().item()
    return loss, info


def edit_distance(ref: List[str], hyp: List[str]) -> int:
    m, n = len(ref), len(hyp)
    dp = list(range(n + 1))
    for i in range(1, m + 1):
        prev = dp[0]
        dp[0] = i
        for j in range(1, n + 1):
            temp = dp[j]
            if ref[i - 1] == hyp[j - 1]:
                dp[j] = prev
            else:
                dp[j] = 1 + min(prev, dp[j], dp[j - 1])
            prev = temp
    return dp[n]


@torch.no_grad()
def evaluate_validation(
    params: AttributeDict,
    model: nn.Module,
    sp: spm.SentencePieceProcessor,
    valid_dl: torch.utils.data.DataLoader,
) -> Tuple[MetricsTracker, float, float]:
    model.eval()
    device = next(model.parameters()).device
    tot_loss = MetricsTracker()

    total_word_err = 0
    total_words = 0
    total_char_err = 0
    total_chars = 0
    sample_Target = []

    for batch_idx, batch in enumerate(valid_dl):
        loss, loss_info = compute_loss(
            params=params,
            model=model,
            sp=sp,
            batch=batch,
            is_training=False,
        )
        tot_loss = tot_loss + loss_info

        # Also run greedy decoding on the first 4 validation batches (~60 utterances) for WER/CER tracking
        if batch_idx < 4:
            feature = batch["inputs"].to(device)
            feature_lens = batch["supervisions"]["num_frames"].to(device)
            texts = batch["supervisions"]["text"]
            encoder_out, encoder_out_lens = model.forward_encoder(feature, feature_lens)
            hyps_ids = greedy_search_batch(model, encoder_out, encoder_out_lens)
            hyps_txt = sp.decode(hyps_ids)
            for ref_t, hyp_t in zip(texts, hyps_txt):
                ref_w = ref_t.strip().split()
                hyp_w = hyp_t.strip().split()
                total_word_err += edit_distance(ref_w, hyp_w)
                total_words += max(len(ref_w), 1)

                ref_c = list(ref_t.strip())
                hyp_c = list(hyp_t.strip())
                total_char_err += edit_distance(ref_c, hyp_c)
                total_chars += max(len(ref_c), 1)

                if len(sample_Target) < 3:
                    sample_Target.append((ref_t, hyp_t))

    loss_value = tot_loss["loss"] / tot_loss["frames"]
    if loss_value < params.best_valid_loss:
        params.best_valid_epoch = params.cur_epoch
        params.best_valid_loss = loss_value

    wer = (total_word_err / max(total_words, 1)) * 100.0
    cer = (total_char_err / max(total_chars, 1)) * 100.0

    for idx, (r, h) in enumerate(sample_Target):
        logging.info(f"  [Val Sample {idx+1}] REF: {r}")
        logging.info(f"  [Val Sample {idx+1}] HYP: {h}")

    return tot_loss, wer, cer


def save_checkpoint(
    params: AttributeDict,
    model: nn.Module,
    model_avg: Optional[nn.Module] = None,
    optimizer: Optional[torch.optim.Optimizer] = None,
    scheduler: Optional[ Any ] = None,
    sampler: Optional[CutSampler] = None,
    scaler: Optional[Any] = None,
) -> None:
    filename = params.exp_dir / f"epoch-{params.cur_epoch}.pt"
    save_checkpoint_impl(
        filename=filename,
        model=model,
        model_avg=model_avg,
        params=params,
        optimizer=optimizer,
        scheduler=scheduler,
        sampler=sampler,
        scaler=scaler,
        rank=0,
    )
    if params.best_train_epoch == params.cur_epoch:
        copyfile(src=filename, dst=params.exp_dir / "best-train-loss.pt")
    if params.best_valid_epoch == params.cur_epoch:
        copyfile(src=filename, dst=params.exp_dir / "best-valid-loss.pt")


def get_params() -> AttributeDict:
    return AttributeDict(
        {
            "best_train_loss": float("inf"),
            "best_valid_loss": float("inf"),
            "best_train_epoch": -1,
            "best_valid_epoch": -1,
            "batch_idx_train": 0,
            "log_interval": 25,
            "reset_interval": 100,
            "valid_interval": 500,
            "feature_dim": 80,
            "subsampling_factor": 4,
            "warm_step": 600,
            "env_info": get_env_info(),
            # Architecture matching pretrained_streaming.pt
            "num_encoder_layers": "2,2,3,4,3,2",
            "downsampling_factor": "1,2,4,8,4,2",
            "feedforward_dim": "512,768,1024,1536,1024,768",
            "num_heads": "4,4,4,8,4,4",
            "encoder_dim": "192,256,384,512,384,256",
            "query_head_dim": "32",
            "value_head_dim": "12",
            "pos_head_dim": "4",
            "pos_dim": 48,
            "encoder_unmasked_dim": "192,192,256,256,256,192",
            "cnn_module_kernel": "31,31,15,15,15,31",
            "decoder_dim": 512,
            "joiner_dim": 512,
            "causal": True,
            "chunk_size": "16,32,64,-1",
            "left_context_frames": "64,128,256,-1",
            "context_size": 2,
            "prune_range": 5,
            "lm_scale": 0.25,
            "am_scale": 0.0,
            "simple_loss_scale": 0.5,
            "use_fp16": True,
            "ref_duration": 600.0,
            "world_size": 1,
            "average_period": 100,
            "seed": 42,
        }
    )


def main():
    parser = argparse.ArgumentParser()
    parser.add_argument("--exp-dir", type=str, default="/home/adaptive/zipformer_hmong_vn_work/exp")
    parser.add_argument(
        "--bpe-model",
        type=str,
        default="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/data/lang_bpe_300/bpe.model",
    )
    parser.add_argument(
        "--finetune-ckpt",
        type=str,
        default="/home/adaptive/zipformer_hmong_vn_work/pretrained_streaming.pt",
    )
    parser.add_argument("--num-epochs", type=int, default=35)
    parser.add_argument("--start-epoch", type=int, default=1)
    parser.add_argument("--base-lr", type=float, default=0.0035)
    parser.add_argument("--lr-batches", type=float, default=7500.0)
    parser.add_argument("--lr-epochs", type=float, default=15.0)
    parser.add_argument("--max-batches-smoke", type=int, default=0, help="If >0, stop after N batches for smoke test")
    LibriSpeechAsrDataModule.add_arguments(parser)

    args = parser.parse_args()
    params = get_params()
    params.update(vars(args))
    params.exp_dir = Path(params.exp_dir)
    params.exp_dir.mkdir(parents=True, exist_ok=True)

    fix_random_seed(params.seed)
    setup_logger(f"{params.exp_dir}/log/log-train")
    logging.info("Streaming Zipformer Vietnamese Hmong ASR Fine-tuning started")

    device = torch.device("cuda", 0) if torch.cuda.is_available() else torch.device("cpu")
    logging.info(f"Device: {device} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")

    sp = spm.SentencePieceProcessor()
    sp.load(params.bpe_model)
    params.blank_id = sp.piece_to_id("<blk>")
    params.vocab_size = sp.get_piece_size()
    logging.info(f"Loaded BPE model: vocab_size={params.vocab_size}, blank_id={params.blank_id}")

    model = get_model(params)
    num_param = sum(p.numel() for p in model.parameters())
    logging.info(f"Number of model parameters: {num_param:,}")

    if params.start_epoch == 1:
        load_pretrained_streaming_params(params.finetune_ckpt, model)

    model_avg = copy.deepcopy(model).to(torch.float64)
    model.to(device)

    optimizer = ScaledAdam(
        get_parameter_groups_with_lrs(model, lr=params.base_lr, include_names=True),
        lr=params.base_lr,
        clipping_scale=2.0,
    )
    scheduler = Eden(optimizer, params.lr_batches, params.lr_epochs)

    if params.start_epoch > 1:
        ckpt_file = params.exp_dir / f"epoch-{params.start_epoch - 1}.pt"
        saved_params = load_checkpoint(
            ckpt_file,
            model=model,
            model_avg=model_avg,
            optimizer=optimizer,
            scheduler=scheduler,
        )
        for k in ["best_train_epoch", "best_valid_epoch", "batch_idx_train", "best_train_loss", "best_valid_loss"]:
            if k in saved_params:
                params[k] = saved_params[k]

    datamodule = LibriSpeechAsrDataModule(args)
    train_cuts = CutSet.from_file("/home/adaptive/zipformer_hmong_vn_work/fbank/cuts_S.jsonl.gz")
    valid_cuts = CutSet.from_file("/home/adaptive/zipformer_hmong_vn_work/fbank/cuts_DEV.jsonl.gz")

    def filter_cut(c: Cut) -> bool:
        if c.duration < 0.8 or c.duration > 20.0:
            return False
        T = ((c.num_frames - 7) // 2 + 1) // 2
        tokens = sp.encode(c.supervisions[0].text, out_type=int)
        return len(tokens) > 0 and T > len(tokens)

    train_cuts = train_cuts.filter(filter_cut)
    valid_cuts = valid_cuts.filter(filter_cut)

    train_dl = datamodule.train_dataloaders(train_cuts)
    valid_dl = datamodule.valid_dataloaders(valid_cuts)

    scaler = create_grad_scaler(enabled=params.use_fp16, init_scale=1.0)
    tb_writer = SummaryWriter(log_dir=f"{params.exp_dir}/tensorboard")

    for epoch in range(params.start_epoch, params.num_epochs + 1):
        scheduler.step_epoch(epoch - 1)
        fix_random_seed(params.seed + epoch - 1)
        train_dl.sampler.set_epoch(epoch - 1)
        params.cur_epoch = epoch

        model.train()
        tot_loss = MetricsTracker()

        for batch_idx, batch in enumerate(train_dl):
            params.batch_idx_train += 1
            batch_size = len(batch["supervisions"]["text"])

            set_batch_count(model, get_adjusted_batch_count(params))

            try:
                with torch_autocast(enabled=params.use_fp16):
                    loss, loss_info = compute_loss(
                        params=params,
                        model=model,
                        sp=sp,
                        batch=batch,
                        is_training=True,
                    )
                tot_loss = (tot_loss * (1 - 1 / params.reset_interval)) + loss_info
                scaler.scale(loss).backward()
                scheduler.step_batch(params.batch_idx_train)
                scaler.step(optimizer)
                scaler.update()
                optimizer.zero_grad()
            except RuntimeError as e:
                if "out of memory" in str(e).lower():
                    logging.warning(f"CUDA OOM at batch {batch_idx}, clearing cache and skipping batch")
                    optimizer.zero_grad()
                    torch.cuda.empty_cache()
                    continue
                raise

            if params.batch_idx_train % params.average_period == 0:
                update_averaged_model(
                    params=params,
                    model_cur=model,
                    model_avg=model_avg,
                )

            if batch_idx % params.log_interval == 0:
                cur_lr = max(scheduler.get_last_lr())
                logging.info(
                    f"Epoch {epoch}/{params.num_epochs}, batch {batch_idx}, "
                    f"loss[{loss_info}], tot_loss[{tot_loss}], "
                    f"bs:{batch_size}, lr:{cur_lr:.2e}, "
                    f"vram:{torch.cuda.max_memory_allocated()//1000000}MB"
                )

            if params.max_batches_smoke > 0 and batch_idx + 1 >= params.max_batches_smoke:
                logging.info(f"Reached smoke test batch limit ({params.max_batches_smoke}). Running validation...")
                break

        train_loss_val = tot_loss["loss"] / max(tot_loss["frames"], 1)
        if train_loss_val < params.best_train_loss:
            params.best_train_loss = train_loss_val
            params.best_train_epoch = epoch

        valid_info, val_wer, val_cer = evaluate_validation(
            params=params,
            model=model,
            sp=sp,
            valid_dl=valid_dl,
        )
        val_loss_val = valid_info["loss"] / max(valid_info["frames"], 1)
        logging.info(
            f"===> Epoch {epoch} Validation: loss={val_loss_val:.4f} (best={params.best_valid_loss:.4f} @ ep {params.best_valid_epoch}), "
            f"Greedy WER={val_wer:.2f}%, CER={val_cer:.2f}%"
        )

        if tb_writer is not None:
            tb_writer.add_scalar("train/loss", train_loss_val, epoch)
            tb_writer.add_scalar("val/loss", val_loss_val, epoch)
            tb_writer.add_scalar("val/wer", val_wer, epoch)
            tb_writer.add_scalar("val/cer", val_cer, epoch)

        save_checkpoint(
            params=params,
            model=model,
            model_avg=model_avg,
            optimizer=optimizer,
            scheduler=scheduler,
            sampler=train_dl.sampler,
            scaler=scaler,
        )

        import gc
        gc.collect()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        if params.max_batches_smoke > 0:
            logging.info("Smoke test complete!")
            break

    logging.info("Streaming Zipformer ASR Fine-tuning complete!")


if __name__ == "__main__":
    main()

