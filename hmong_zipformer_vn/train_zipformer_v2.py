#!/usr/bin/env python3
"""
Fine-tune Streaming Zipformer2 Transducer ASR V2 (Gold ~35h + MUSAN Noise Aug)
trên tiếng Mông Việt Nam (Chữ Mông Việt Nam - MVN).

Cải tiến so với V1:
  - Dữ liệu sạch gấp ~3x (22,380 câu ~35.3h), chia Dev/Test theo bài viết (Article-Disjoint).
  - Bật MUSAN noise CutMix (p=0.5, SNR 10-20dB) + SpecAugment + Speed Perturbation 3x.
  - Theo dõi và ghi CSV đầy đủ Loss & Accuracy (Train Loss, Val Loss, Greedy WER, Word Acc, CER, Char Acc).
  - Lưu riêng best-valid-loss.pt & best-valid-wer.pt vào exp_v2/.
"""
import argparse
import copy
import csv
import ctypes
import gc
import logging
import math
import os
import sys
import time
import warnings
from pathlib import Path
from shutil import copyfile
from typing import Any, List, Optional, Tuple

ICE_ROOT = Path(os.environ.get("ICE_ROOT", "/home/adaptive/zipformer_hmong_vn_work/icefall"))
ZIP_DIR = ICE_ROOT / "egs/librispeech/ASR/zipformer"
sys.path.insert(0, str(ZIP_DIR))
sys.path.insert(0, str(ICE_ROOT))

import k2
import sentencepiece as spm
import torch
import torch.nn as nn
from asr_datamodule import LibriSpeechAsrDataModule
from decoder import Decoder
from joiner import Joiner
from lhotse import CutSet
from lhotse.cut import Cut
from lhotse.dataset import CutMix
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
from icefall.utils import (
    AttributeDict,
    MetricsTracker,
    create_grad_scaler,
    get_parameter_groups_with_lrs,
    setup_logger,
    torch_autocast,
)

try:
    _LIBC = ctypes.CDLL("libc.so.6")
except OSError:
    _LIBC = None


def _trim_host_memory() -> None:
    """Return freed glibc heap pages back to WSL kernel to prevent swap bloat."""
    if _LIBC is not None:
        try:
            _LIBC.malloc_trim(0)
        except Exception:
            pass


def _get_rss_mb() -> int:
    """Read current process resident set size in MiB from /proc/self/status."""
    try:
        with open("/proc/self/status", "r", encoding="utf-8") as f:
            for line in f:
                if line.startswith("VmRSS:"):
                    return int(line.split()[1]) // 1024
    except Exception:
        pass
    return 0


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
    return AsrModel(
        encoder_embed=get_encoder_embed(params),
        encoder=get_encoder_model(params),
        decoder=get_decoder_model(params),
        joiner=get_joiner_model(params),
        encoder_dim=max(_to_int_tuple(params.encoder_dim)),
        decoder_dim=params.decoder_dim,
        vocab_size=params.vocab_size,
        use_transducer=True,
        use_ctc=False,
    )


def load_pretrained_streaming_params(ckpt_path: str, model: nn.Module) -> None:
    logging.info(f"Loading init checkpoint from {ckpt_path}")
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
                new_val = dst_val.clone()
                new_val[0] = src_val[0]
                dst_sd[k] = new_val
                loaded_partial += 1
                logging.info(f"Transferred <blk> row 0 for {k}: {src_val.shape} -> {dst_val.shape}")
    model.load_state_dict(dst_sd, strict=True)
    logging.info(f"Loaded {loaded_exact}/{len(dst_sd)} tensors exactly and {loaded_partial} vocab tensors.")


@torch.no_grad()
def greedy_search_batch(
    model: nn.Module,
    encoder_out: Tensor,
    encoder_out_lens: Tensor,
) -> List[List[int]]:
    blank_id = model.decoder.blank_id
    context_size = model.decoder.context_size
    device = encoder_out.device
    B = encoder_out.size(0)
    am_proj = model.joiner.encoder_proj(encoder_out)

    hyps: List[List[int]] = []
    for b in range(B):
        T = int(encoder_out_lens[b].item())
        hyp: List[int] = []
        decoder_input = torch.full((1, context_size), fill_value=blank_id, dtype=torch.int64, device=device)
        decoder_out = model.decoder(decoder_input, need_pad=False)
        lm_proj = model.joiner.decoder_proj(decoder_out).squeeze(1)

        for t in range(T):
            cur_am = am_proj[b : b + 1, t]
            logits = model.joiner(cur_am, lm_proj, project_input=False)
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


@torch.no_grad()
def apply_phonemic_fbank_aug(feature: Tensor) -> Tensor:
    """Physically grounded phone-mic + room-reverb + quiet-gain augmentation in 80-bin log-mel domain."""
    B, T, D = feature.shape
    device = feature.device
    x = feature.float().clone()
    apply_mask = torch.rand(B, device=device) < 0.55
    if not apply_mask.any():
        return feature

    idx = torch.nonzero(apply_mask, as_tuple=False).squeeze(-1)
    n = idx.numel()
    sub = x[idx]

    # 1. Causal exponential room reverberation (~30% overall)
    rev_mask = torch.rand(n, device=device) < 0.55
    if rev_mask.any() and T > 16:
        r_idx = torch.nonzero(rev_mask, as_tuple=False).squeeze(-1)
        rn = r_idx.numel()
        K = 16
        ks = torch.arange(K, device=device, dtype=torch.float32).unsqueeze(0)
        tau = torch.empty((rn, 1), device=device).uniform_(2.5, 8.0)
        alpha = torch.empty((rn, 1), device=device).uniform_(0.08, 0.32)
        ker = alpha * torch.exp(-ks / tau)
        ker[:, 0] = 1.0
        ker = ker / ker.sum(dim=1, keepdim=True)
        ker_flip = torch.flip(ker, dims=[1]).unsqueeze(1).expand(rn, D, K).reshape(rn * D, 1, K)
        s_rev = sub[r_idx]
        s_max = s_rev.amax(dim=(1, 2), keepdim=True)
        eng = torch.exp((s_rev - s_max).clamp(min=-25.0, max=0.0))
        eng_in = eng.transpose(1, 2).reshape(1, rn * D, T)
        eng_pad = torch.nn.functional.pad(eng_in, (K - 1, 0), mode="replicate")
        eng_out = torch.nn.functional.conv1d(eng_pad, ker_flip, groups=rn * D)
        eng_out = eng_out.reshape(rn, D, T).transpose(1, 2)
        sub[r_idx] = torch.log(eng_out.clamp(min=1e-11)) + s_max

    # 2. Phone-mic bandpass EQ (bass high-pass + treble low-pass + gentle tilt)
    eq_mask = torch.rand(n, device=device) < 0.85
    if eq_mask.any():
        e_idx = torch.nonzero(eq_mask, as_tuple=False).squeeze(-1)
        en = e_idx.numel()
        bins = torch.arange(D, device=device, dtype=torch.float32)
        bass_shape = ((12.0 - bins).clamp(min=0.0) / 12.0).pow(1.5).unsqueeze(0)
        treb_shape = ((bins - 50.0).clamp(min=0.0) / 29.0).pow(1.5).unsqueeze(0)
        tilt_shape = ((bins - 39.5) / 39.5).unsqueeze(0)
        bass_db = torch.empty((en, 1), device=device).uniform_(0.3, 2.4)
        treb_db = torch.empty((en, 1), device=device).uniform_(0.2, 1.6)
        tilt = torch.empty((en, 1), device=device).uniform_(-0.4, 0.4)
        eq_curve = -(bass_db * bass_shape) - (treb_db * treb_shape) + (tilt * tilt_shape)
        sub[e_idx] = sub[e_idx] + eq_curve.unsqueeze(1)

    # 3. Quiet/loud phone-mic gain shift (-16.5 dB to +3.5 dB -> -3.8 to +0.8 nat-log)
    gain_shift = torch.empty((n, 1, 1), device=device).uniform_(-3.8, 0.8)
    sub = sub + gain_shift

    # 4. Phone-mic self-noise floor elevation (~25% overall)
    nf_mask = torch.rand(n, device=device) < 0.45
    if nf_mask.any():
        nf_idx = torch.nonzero(nf_mask, as_tuple=False).squeeze(-1)
        nfn = nf_idx.numel()
        floor = torch.empty((nfn, 1, 1), device=device).uniform_(-14.5, -10.5)
        sub[nf_idx] = torch.logaddexp(sub[nf_idx], floor.expand_as(sub[nf_idx]))

    x[idx] = sub.clamp(min=-20.0, max=12.0)
    return x.to(feature.dtype)


@torch.no_grad()
def apply_heavy_reverb_fbank_aug(feature: Tensor) -> Tensor:
    """V7 Heavy Room Reverb (RT60 up to 0.75s, K=65 frames + early reflections) + Phone-Mic EQ
    + Colored Ambient Noise + Extreme Quiet Gain (Combo Field Hell) in 80-bin log-mel domain."""
    with torch.amp.autocast("cuda", enabled=False):
        B, T, D = feature.shape
        device = feature.device
        x = feature.float().clone()
        apply_mask = torch.rand(B, device=device) < 0.65
        if not apply_mask.any():
            return feature

        idx = torch.nonzero(apply_mask, as_tuple=False).squeeze(-1)
        n = idx.numel()
        sub = x[idx]

        # 1. Multi-regime causal room reverb: K=65 frames (650ms) + 2 early wall reflections (~70% of aug)
        rev_mask = torch.rand(n, device=device) < 0.70
        if rev_mask.any() and T > 32:
            r_idx = torch.nonzero(rev_mask, as_tuple=False).squeeze(-1)
            rn = r_idx.numel()
            K = min(65, T - 1)
            ks = torch.arange(K, device=device, dtype=torch.float32).unsqueeze(0)
            heavy = (torch.rand((rn, 1), device=device) < 0.60).float()
            tau = heavy * torch.empty((rn, 1), device=device).uniform_(10.0, 24.0) + (1.0 - heavy) * torch.empty((rn, 1), device=device).uniform_(2.5, 9.0)
            alpha = heavy * torch.empty((rn, 1), device=device).uniform_(0.30, 0.90) + (1.0 - heavy) * torch.empty((rn, 1), device=device).uniform_(0.08, 0.30)
            ker = alpha * torch.exp(-ks / tau)
            ker[:, 0] = 1.0
            if K > 9:
                t1 = torch.randint(2, 5, (rn,), device=device)
                t2 = torch.randint(5, 9, (rn,), device=device)
                a1 = heavy.squeeze(1) * torch.empty((rn,), device=device).uniform_(0.20, 0.55)
                a2 = heavy.squeeze(1) * torch.empty((rn,), device=device).uniform_(0.12, 0.35)
                ar = torch.arange(rn, device=device)
                ker[ar, t1] = ker[ar, t1] + a1
                ker[ar, t2] = ker[ar, t2] + a2
            ker = ker / ker.sum(dim=1, keepdim=True).clamp(min=1e-6)
            ker_flip = torch.flip(ker, dims=[1]).unsqueeze(1).expand(rn, D, K).reshape(rn * D, 1, K)
            s_rev = sub[r_idx]
            s_max = s_rev.amax(dim=(1, 2), keepdim=True)
            eng = torch.exp((s_rev - s_max).clamp(min=-20.0, max=0.0))
            eng_in = eng.transpose(1, 2).reshape(1, rn * D, T)
            eng_pad = torch.nn.functional.pad(eng_in, (K - 1, 0), mode="replicate")
            eng_out = torch.nn.functional.conv1d(eng_pad, ker_flip, groups=rn * D)
            eng_out = eng_out.reshape(rn, D, T).transpose(1, 2)
            sub[r_idx] = torch.log(eng_out.clamp(min=1e-7)) + s_max

        # 2. Phone-mic / walkie-talkie bandpass EQ (~80% of aug)
        eq_mask = torch.rand(n, device=device) < 0.80
        if eq_mask.any():
            e_idx = torch.nonzero(eq_mask, as_tuple=False).squeeze(-1)
            en = e_idx.numel()
            bins = torch.arange(D, device=device, dtype=torch.float32)
            bass_shape = ((14.0 - bins).clamp(min=0.0) / 14.0).pow(1.5).unsqueeze(0)
            treb_shape = ((bins - 48.0).clamp(min=0.0) / 31.0).pow(1.5).unsqueeze(0)
            tilt_shape = ((bins - 39.5) / 39.5).unsqueeze(0)
            bass_db = torch.empty((en, 1), device=device).uniform_(0.4, 3.0)
            treb_db = torch.empty((en, 1), device=device).uniform_(0.3, 2.2)
            tilt = torch.empty((en, 1), device=device).uniform_(-0.5, 0.5)
            eq_curve = -(bass_db * bass_shape) - (treb_db * treb_shape) + (tilt * tilt_shape)
            sub[e_idx] = sub[e_idx] + eq_curve.unsqueeze(1)

        # 3. Colored non-stationary ambient noise floor relative to utterance energy (~50% of aug, Combo Hell!)
        nf_mask = torch.rand(n, device=device) < 0.50
        if nf_mask.any():
            nf_idx = torch.nonzero(nf_mask, as_tuple=False).squeeze(-1)
            nfn = nf_idx.numel()
            s_nf = sub[nf_idx]
            speech_lvl = s_nf.mean(dim=(1, 2), keepdim=True) + 0.5 * s_nf.std(dim=(1, 2), keepdim=True).clamp(min=0.1)
            snr_nat = torch.empty((nfn, 1, 1), device=device).uniform_(-3.7, -0.7)
            bins = torch.arange(D, device=device, dtype=torch.float32)
            color_tilt = torch.empty((nfn, 1, 1), device=device).uniform_(-1.2, 0.4) * ((bins - 39.5) / 39.5).view(1, 1, D)
            noise_base = speech_lvl + snr_nat + color_tilt
            mod = torch.randn((nfn, max(2, T // 8), 1), device=device) * 0.45
            mod = torch.nn.functional.interpolate(mod.transpose(1, 2), size=T, mode="linear", align_corners=False).transpose(1, 2)
            noise_spec = (noise_base + mod).clamp(min=-20.0, max=10.0)
            sub[nf_idx] = torch.logaddexp(s_nf, noise_spec)

        # 4. Quiet / distant phone-mic gain shift (-24 dB to +3.5 dB -> -5.2 to +0.8 nat-log)
        gain_shift = torch.empty((n, 1, 1), device=device).uniform_(-5.2, 0.8)
        sub = sub + gain_shift

        sub = torch.nan_to_num(sub, nan=0.0, posinf=12.0, neginf=-20.0)
        x[idx] = sub.clamp(min=-20.0, max=12.0)
        return x.to(feature.dtype)


@torch.no_grad()
def apply_v8_field_aug(feature: Tensor, apply_prob: float = 0.72) -> Tensor:
    """V8 Real-World Field & Multi-Speaker Generalization Aug:
    - VTLN vocal-tract frequency warping (+/-9% mel warp) for unseen native Hmong speakers
    - Guaranteed simultaneous Combo-Field-Hell (heavy room reverb K=75 + phone-mic bandpass +
      colored non-stationary noise + extreme quiet -26dB gain)
    - Comb-filter spectral notches simulating speaker-to-mic & room cavity resonances.
    Runs strictly in FP32 with autocast disabled to guarantee zero FP16 underflow NaNs.
    """
    with torch.amp.autocast("cuda", enabled=False):
        B, T, D = feature.shape
        device = feature.device
        x = feature.float().clone()
        apply_mask = torch.rand(B, device=device) < float(apply_prob)
        if not apply_mask.any():
            return feature

        idx = torch.nonzero(apply_mask, as_tuple=False).squeeze(-1)
        n = idx.numel()
        sub = x[idx]

        # 1. VTLN Speaker Vocal-Tract Frequency Warp (55% of augmented -> unseen native voices)
        vtln_mask = torch.rand(n, device=device) < 0.55
        if vtln_mask.any():
            v_idx = torch.nonzero(vtln_mask, as_tuple=False).squeeze(-1)
            vn = v_idx.numel()
            warp = torch.empty((vn, 1), device=device).uniform_(0.91, 1.09)
            base_bins = torch.arange(D, device=device, dtype=torch.float32).unsqueeze(0)
            src_pos = (base_bins * warp).clamp(0.0, float(D - 1) - 1e-4)
            lo = src_pos.floor().long()
            hi = (lo + 1).clamp(max=D - 1)
            frac = (src_pos - lo.float()).unsqueeze(1)  # [vn, 1, D]
            sv = sub[v_idx]  # [vn, T, D]
            lo_exp = lo.unsqueeze(1).expand(vn, T, D)
            hi_exp = hi.unsqueeze(1).expand(vn, T, D)
            sub[v_idx] = sv.gather(2, lo_exp) * (1.0 - frac) + sv.gather(2, hi_exp) * frac

        # Split augmented batch into 45% simultaneous Combo-Field-Hell vs 55% moderate field
        is_combo = torch.rand(n, device=device) < 0.45

        # 2. Causal room reverb (100% of combo, 55% of moderate)
        rev_mask = is_combo | (torch.rand(n, device=device) < 0.55)
        if rev_mask.any() and T > 32:
            r_idx = torch.nonzero(rev_mask, as_tuple=False).squeeze(-1)
            rn = r_idx.numel()
            K = min(75, T - 1)
            ks = torch.arange(K, device=device, dtype=torch.float32).unsqueeze(0)
            heavy = (is_combo[r_idx] | (torch.rand(rn, device=device) < 0.50)).float().unsqueeze(1)
            tau = heavy * torch.empty((rn, 1), device=device).uniform_(11.0, 26.0) + (1.0 - heavy) * torch.empty((rn, 1), device=device).uniform_(2.5, 9.5)
            alpha = heavy * torch.empty((rn, 1), device=device).uniform_(0.35, 0.95) + (1.0 - heavy) * torch.empty((rn, 1), device=device).uniform_(0.08, 0.30)
            ker = alpha * torch.exp(-ks / tau)
            ker[:, 0] = 1.0
            if K > 12:
                t1 = torch.randint(2, 5, (rn,), device=device)
                t2 = torch.randint(5, 9, (rn,), device=device)
                t3 = torch.randint(8, 12, (rn,), device=device)
                hs = heavy.squeeze(1)
                ar = torch.arange(rn, device=device)
                ker[ar, t1] = ker[ar, t1] + hs * torch.empty((rn,), device=device).uniform_(0.22, 0.58)
                ker[ar, t2] = ker[ar, t2] + hs * torch.empty((rn,), device=device).uniform_(0.14, 0.38)
                ker[ar, t3] = ker[ar, t3] + hs * torch.empty((rn,), device=device).uniform_(0.08, 0.25)
            ker = ker / ker.sum(dim=1, keepdim=True).clamp(min=1e-6)
            ker_flip = torch.flip(ker, dims=[1]).unsqueeze(1).expand(rn, D, K).reshape(rn * D, 1, K)
            s_rev = sub[r_idx]
            s_max = s_rev.amax(dim=(1, 2), keepdim=True)
            eng = torch.exp((s_rev - s_max).clamp(min=-20.0, max=0.0))
            eng_in = eng.transpose(1, 2).reshape(1, rn * D, T)
            eng_pad = torch.nn.functional.pad(eng_in, (K - 1, 0), mode="replicate")
            eng_out = torch.nn.functional.conv1d(eng_pad, ker_flip, groups=rn * D)
            eng_out = eng_out.reshape(rn, D, T).transpose(1, 2)
            sub[r_idx] = torch.log(eng_out.clamp(min=1e-7)) + s_max

        # 3. Phone-mic / speaker-to-mic bandpass EQ (100% of combo, 75% of moderate)
        eq_mask = is_combo | (torch.rand(n, device=device) < 0.75)
        if eq_mask.any():
            e_idx = torch.nonzero(eq_mask, as_tuple=False).squeeze(-1)
            en = e_idx.numel()
            bins = torch.arange(D, device=device, dtype=torch.float32)
            bass_shape = ((15.0 - bins).clamp(min=0.0) / 15.0).pow(1.5).unsqueeze(0)
            treb_shape = ((bins - 46.0).clamp(min=0.0) / 33.0).pow(1.5).unsqueeze(0)
            tilt_shape = ((bins - 39.5) / 39.5).unsqueeze(0)
            bass_db = torch.empty((en, 1), device=device).uniform_(0.5, 3.4)
            treb_db = torch.empty((en, 1), device=device).uniform_(0.4, 2.6)
            tilt = torch.empty((en, 1), device=device).uniform_(-0.6, 0.6)
            eq_curve = -(bass_db * bass_shape) - (treb_db * treb_shape) + (tilt * tilt_shape)
            sub[e_idx] = sub[e_idx] + eq_curve.unsqueeze(1)

        # 4. Comb-filter spectral notch (35% of augmented -> mic cavity / room resonance)
        notch_mask = torch.rand(n, device=device) < 0.35
        if notch_mask.any():
            nt_idx = torch.nonzero(notch_mask, as_tuple=False).squeeze(-1)
            bins = torch.arange(D, device=device, dtype=torch.float32).unsqueeze(0)
            ntn = nt_idx.numel()
            center = torch.empty((ntn, 1), device=device).uniform_(12.0, 62.0)
            sigma = torch.empty((ntn, 1), device=device).uniform_(1.8, 4.5)
            depth = torch.empty((ntn, 1), device=device).uniform_(0.8, 3.0)
            notch = -depth * torch.exp(-0.5 * ((bins - center) / sigma).pow(2))
            sub[nt_idx] = sub[nt_idx] + notch.unsqueeze(1)

        # 5. Non-stationary colored ambient noise (100% of combo, 35% of moderate)
        nf_mask = is_combo | (torch.rand(n, device=device) < 0.35)
        if nf_mask.any():
            nf_idx = torch.nonzero(nf_mask, as_tuple=False).squeeze(-1)
            nfn = nf_idx.numel()
            s_nf = sub[nf_idx]
            speech_lvl = s_nf.mean(dim=(1, 2), keepdim=True) + 0.5 * s_nf.std(dim=(1, 2), keepdim=True).clamp(min=0.1)
            snr_nat = torch.empty((nfn, 1, 1), device=device).uniform_(-3.6, -0.5)
            bins = torch.arange(D, device=device, dtype=torch.float32)
            color_tilt = torch.empty((nfn, 1, 1), device=device).uniform_(-1.3, 0.5) * ((bins - 39.5) / 39.5).view(1, 1, D)
            noise_base = speech_lvl + snr_nat + color_tilt
            mod = torch.randn((nfn, max(2, T // 8), 1), device=device) * 0.50
            mod = torch.nn.functional.interpolate(mod.transpose(1, 2), size=T, mode="linear", align_corners=False).transpose(1, 2)
            noise_spec = (noise_base + mod).clamp(min=-20.0, max=10.0)
            sub[nf_idx] = torch.logaddexp(s_nf, noise_spec)

        # 6. Quiet / distant phone-mic gain shift (-26 dB to +4 dB -> -6.0 to +0.9 nat-log)
        gain_shift = torch.empty((n, 1, 1), device=device).uniform_(-6.0, 0.9)
        sub = sub + gain_shift

        sub = torch.nan_to_num(sub, nan=0.0, posinf=12.0, neginf=-20.0)
        x[idx] = sub.clamp(min=-20.0, max=12.0)
        return x.to(feature.dtype)


def compute_loss(
    params: AttributeDict,
    model: nn.Module,
    sp: spm.SentencePieceProcessor,
    batch: dict,
    is_training: bool,
) -> Tuple[Tensor, MetricsTracker]:
    device = next(model.parameters()).device
    feature = batch["inputs"].to(device)
    if is_training and getattr(params, "enable_v8_field_aug", False):
        cur_p = float(getattr(params, "cur_field_aug_prob", getattr(params, "field_aug_prob", 0.72)))
        feature = apply_v8_field_aug(feature, apply_prob=cur_p)
    elif is_training and getattr(params, "enable_heavy_reverb_aug", False):
        feature = apply_heavy_reverb_fbank_aug(feature)
    elif is_training and getattr(params, "enable_phonemic_aug", False):
        feature = apply_phonemic_fbank_aug(feature)
    supervisions = batch["supervisions"]
    feature_lens = supervisions["num_frames"].to(device)
    y = k2.RaggedTensor(sp.encode(supervisions["text"], out_type=int))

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
        step = params.batch_idx_train
        warm = params.warm_step
        simple_scale = s if step >= warm else 1.0 - (step / warm) * (1.0 - s)
        pruned_scale = 1.0 if step >= warm else 0.1 + 0.9 * (step / warm)
        loss = simple_scale * simple_loss + pruned_scale * pruned_loss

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
        prev, dp[0] = dp[0], i
        for j in range(1, n + 1):
            temp = dp[j]
            dp[j] = prev if ref[i - 1] == hyp[j - 1] else 1 + min(prev, dp[j], dp[j - 1])
            prev = temp
    return dp[n]


@torch.no_grad()
def evaluate_validation(
    params: AttributeDict,
    model: nn.Module,
    sp: spm.SentencePieceProcessor,
    valid_dl: torch.utils.data.DataLoader,
    max_decode_batches: int = 50,
) -> Tuple[MetricsTracker, float, float]:
    model.eval()
    device = next(model.parameters()).device
    tot_loss = MetricsTracker()
    total_word_err, total_words = 0, 0
    total_char_err, total_chars = 0, 0
    sample_target = []

    for batch_idx, batch in enumerate(valid_dl):
        with torch_autocast(enabled=params.use_fp16):
            _, loss_info = compute_loss(params=params, model=model, sp=sp, batch=batch, is_training=False)
        tot_loss = tot_loss + loss_info

        if batch_idx < max_decode_batches:
            feature = batch["inputs"].to(device)
            feature_lens = batch["supervisions"]["num_frames"].to(device)
            # Pad 50 frames (~0.5s) at tail so causal streaming encoder emits final syllable cleanly
            pad_frames = torch.zeros((feature.size(0), 50, feature.size(2)), dtype=feature.dtype, device=device)
            feature_padded = torch.cat([feature, pad_frames], dim=1)
            lens_padded = feature_lens + 50
            with torch_autocast(enabled=params.use_fp16):
                encoder_out, encoder_out_lens = model.forward_encoder(feature_padded, lens_padded)
                hyps_ids = greedy_search_batch(model, encoder_out, encoder_out_lens)
            hyps_txt = sp.decode(hyps_ids)
            for ref_t, hyp_t in zip(batch["supervisions"]["text"], hyps_txt):
                ref_w = ref_t.strip().split()
                hyp_w = hyp_t.strip().split()
                total_word_err += edit_distance(ref_w, hyp_w)
                total_words += max(len(ref_w), 1)
                total_char_err += edit_distance(list(ref_t.strip()), list(hyp_t.strip()))
                total_chars += max(len(ref_t.strip()), 1)
                if len(sample_target) < 3:
                    sample_target.append((ref_t, hyp_t))

    loss_value = tot_loss["loss"] / max(tot_loss["frames"], 1)
    wer = (total_word_err / max(total_words, 1)) * 100.0
    cer = (total_char_err / max(total_chars, 1)) * 100.0

    if loss_value < params.best_valid_loss:
        params.best_valid_epoch = params.cur_epoch
        params.best_valid_loss = loss_value
    if wer < params.best_valid_wer:
        params.best_valid_wer_epoch = params.cur_epoch
        params.best_valid_wer = wer

    for idx, (r, h) in enumerate(sample_target):
        logging.info(f"  [Val Sample {idx+1}] REF: {r}")
        logging.info(f"  [Val Sample {idx+1}] HYP: {h}")

    return tot_loss, wer, cer


def save_checkpoint(
    params: AttributeDict,
    model: nn.Module,
    model_avg: Optional[nn.Module] = None,
    optimizer: Optional[torch.optim.Optimizer] = None,
    scheduler: Optional[Any] = None,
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
    if not params.skip_best_checkpoint_copies:
        if params.best_train_epoch == params.cur_epoch:
            copyfile(src=filename, dst=params.exp_dir / "best-train-loss.pt")
        if params.best_valid_epoch == params.cur_epoch:
            copyfile(src=filename, dst=params.exp_dir / "best-valid-loss.pt")
        if params.best_valid_wer_epoch == params.cur_epoch:
            copyfile(src=filename, dst=params.exp_dir / "best-valid-wer.pt")
    old_epoch = params.cur_epoch - 3
    if old_epoch >= 1:
        old_file = params.exp_dir / f"epoch-{old_epoch}.pt"
        if old_file.exists():
            old_file.unlink()
            logging.info(f"Pruned old checkpoint {old_file.name}")


def append_metrics_csv(csv_path: Path, row: dict):
    write_header = not csv_path.exists()
    with open(csv_path, "a", newline="", encoding="utf-8") as f:
        writer = csv.DictWriter(f, fieldnames=list(row.keys()))
        if write_header:
            writer.writeheader()
        writer.writerow(row)


def get_params() -> AttributeDict:
    return AttributeDict(
        {
            "best_train_loss": float("inf"),
            "best_valid_loss": float("inf"),
            "best_valid_wer": float("inf"),
            "best_train_epoch": -1,
            "best_valid_epoch": -1,
            "best_valid_wer_epoch": -1,
            "batch_idx_train": 0,
            "log_interval": 50,
            "reset_interval": 150,
            "feature_dim": 80,
            "subsampling_factor": 4,
            "warm_step": 600,
            "env_info": get_env_info(),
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
    parser.add_argument("--exp-dir", type=str, default="/home/adaptive/zipformer_hmong_vn_work/exp_v2")
    parser.add_argument("--skip-best-checkpoint-copies", action="store_true",
                        help="Save epoch checkpoints only, avoiding duplicate best checkpoints in single-epoch experiments.")
    parser.add_argument("--bpe-model", type=str, default="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/data/lang_bpe_300/bpe.model")
    parser.add_argument("--finetune-ckpt", type=str, default="/home/adaptive/zipformer_hmong_vn_work/pretrained_streaming.pt")
    parser.add_argument("--metrics-csv", type=str, default="/mnt/c/Users/Admin/Documents/learn/voice_recognition/hmong_zipformer_vn/metrics_v2.csv")
    parser.add_argument("--num-epochs", type=int, default=25)
    parser.add_argument("--start-epoch", type=int, default=1)
    parser.add_argument("--base-lr", type=float, default=0.0025)
    parser.add_argument("--lr-batches", type=float, default=15000.0)
    parser.add_argument("--lr-epochs", type=float, default=12.0)
    parser.add_argument("--max-batches-smoke", type=int, default=0)
    parser.add_argument("--freeze-encoder", action="store_true")
    parser.add_argument("--save-smoke-weights", action="store_true",
                        help="Save weights for independent decoding after a bounded training run.")
    parser.add_argument("--musan-snr", type=float, nargs=2, metavar=("MIN_DB", "MAX_DB"),
                        help="Override the noise mixing SNR interval when MUSAN is enabled.")
    parser.add_argument("--enable-phonemic-aug", action="store_true",
                        help="Enable physically grounded phone-mic (quiet gain, bandpass EQ, causal RIR) fbank aug.")
    parser.add_argument("--enable-heavy-reverb-aug", action="store_true",
                        help="Enable V7 heavy concrete room reverb (RT60~0.7s) + colored noise + phone-mic combo aug.")
    parser.add_argument("--enable-v8-field-aug", action="store_true",
                        help="Enable V8 VTLN speaker warp + guaranteed simultaneous Combo-Field-Hell + comb-filter notch aug.")
    parser.add_argument("--field-aug-prob", type=float, default=0.72,
                        help="Probability of applying V8 field augmentation per utterance (default 0.72; use 0.45 with real MUSAN).")
    parser.add_argument("--polish-last-epochs", type=int, default=0,
                        help="Reduce field_aug_prob to 0.25 during the final K epochs to sharpen clean/tone boundaries.")
    parser.add_argument("--max-wall-minutes", type=float, default=0.0,
                        help="Cleanly stop after finishing an epoch if elapsed wall time exceeds this limit (0 = unlimited).")
    parser.add_argument("--num-encoder-layers", type=str, default="2,2,3,4,3,2")
    parser.add_argument("--encoder-dim", type=str, default="192,256,384,512,384,256")
    parser.add_argument("--feedforward-dim", type=str, default="512,768,1024,1536,1024,768")
    parser.add_argument("--encoder-unmasked-dim", type=str, default="192,192,256,256,256,192")
    LibriSpeechAsrDataModule.add_arguments(parser)

    args = parser.parse_args()
    if args.musan_snr is not None:
        lower_db, upper_db = args.musan_snr
        if not args.enable_musan or not all(map(math.isfinite, args.musan_snr)) or lower_db > upper_db:
            parser.error("--musan-snr requires --enable-musan True and finite MIN_DB <= MAX_DB")
    params = get_params()
    params.update(vars(args))
    params.exp_dir = Path(params.exp_dir)
    params.exp_dir.mkdir(parents=True, exist_ok=True)
    metrics_csv = Path(params.metrics_csv)
    if args.start_epoch == 1 and args.max_batches_smoke == 0 and metrics_csv.exists():
        metrics_csv.unlink()

    fix_random_seed(params.seed)
    setup_logger(f"{params.exp_dir}/log/log-train")
    logging.info("Streaming Zipformer Vietnamese Hmong ASR V2 Fine-tuning started")

    device = torch.device("cuda", 0) if torch.cuda.is_available() else torch.device("cpu")
    if torch.cuda.is_available():
        torch.backends.cuda.matmul.allow_tf32 = True
        torch.backends.cudnn.allow_tf32 = True
        torch.set_float32_matmul_precision("high")
    logging.info(f"Device: {device} ({torch.cuda.get_device_name(0) if torch.cuda.is_available() else 'CPU'})")

    sp = spm.SentencePieceProcessor()
    sp.load(params.bpe_model)
    params.blank_id = sp.piece_to_id("<blk>")
    params.vocab_size = sp.get_piece_size()

    model = get_model(params)
    num_param = sum(p.numel() for p in model.parameters())
    logging.info(f"Model parameters: {num_param:,} | Vocab: {params.vocab_size} | MUSAN={args.enable_musan}")

    if params.start_epoch == 1:
        load_pretrained_streaming_params(params.finetune_ckpt, model)

    model_avg = copy.deepcopy(model).to(torch.float64)
    if args.freeze_encoder:
        model.encoder.requires_grad_(False)
        model.encoder_embed.requires_grad_(False)
        logging.info("Trainable parameters with encoder frozen: %d",
                     sum(p.numel() for p in model.parameters() if p.requires_grad))
    model.to(device)

    optimizer = ScaledAdam(
        get_parameter_groups_with_lrs(model, lr=params.base_lr, include_names=True),
        lr=params.base_lr,
        clipping_scale=2.0,
    )
    scheduler = Eden(optimizer, params.lr_batches, params.lr_epochs)

    if params.start_epoch > 1:
        ckpt_file = params.exp_dir / f"epoch-{params.start_epoch - 1}.pt"
        saved_params = load_checkpoint(ckpt_file, model=model, model_avg=model_avg, optimizer=optimizer, scheduler=scheduler)
        for k in ["best_train_epoch", "best_valid_epoch", "best_valid_wer_epoch", "batch_idx_train", "best_train_loss", "best_valid_loss", "best_valid_wer"]:
            if k in saved_params:
                params[k] = saved_params[k]

    datamodule = LibriSpeechAsrDataModule(args)
    train_cuts = CutSet.from_file(Path(args.manifest_dir) / "cuts_S.jsonl.gz")
    valid_cuts = CutSet.from_file(Path(args.manifest_dir) / "cuts_DEV.jsonl.gz")

    def filter_cut(c: Cut) -> bool:
        if c.duration < 0.8 or c.duration > 20.0:
            return False
        T = ((c.num_frames - 7) // 2 + 1) // 2
        tokens = sp.encode(c.supervisions[0].text, out_type=int)
        return len(tokens) > 0 and T > len(tokens)

    train_cuts = train_cuts.filter(filter_cut)
    valid_cuts = valid_cuts.filter(filter_cut)

    train_dl = datamodule.train_dataloaders(train_cuts)
    if args.musan_snr is not None:
        transforms = train_dl.dataset.cut_transforms
        matches = [index for index, transform in enumerate(transforms) if isinstance(transform, CutMix)]
        if len(matches) != 1:
            raise RuntimeError("Expected one CutMix transform in the training dataset")
        noise_cuts = CutSet.from_file(Path(args.manifest_dir) / "musan_cuts.jsonl.gz")
        transforms[matches[0]] = CutMix(cuts=noise_cuts, p=0.5, snr=tuple(args.musan_snr), preserve_id=True)
        logging.info("Overrode MUSAN SNR to %s dB", args.musan_snr)
    valid_dl = datamodule.valid_dataloaders(valid_cuts)

    scaler = create_grad_scaler(enabled=params.use_fp16, init_scale=1.0)
    tb_writer = SummaryWriter(log_dir=f"{params.exp_dir}/tensorboard")
    train_wall_start = time.time()

    for epoch in range(params.start_epoch, params.num_epochs + 1):
        scheduler.step_epoch(epoch - 1)
        fix_random_seed(params.seed + epoch - 1)
        train_dl.sampler.set_epoch(epoch - 1)
        params.cur_epoch = epoch
        polish_k = int(getattr(params, "polish_last_epochs", 0) or 0)
        if polish_k > 0 and epoch > (params.num_epochs - polish_k):
            params.cur_field_aug_prob = min(float(params.field_aug_prob), 0.25)
            logging.info(f"[Polish Phase] Epoch {epoch}/{params.num_epochs}: field_aug_prob -> {params.cur_field_aug_prob:.2f}")
        else:
            params.cur_field_aug_prob = float(params.field_aug_prob)

        model.train()
        tot_loss = MetricsTracker()

        for batch_idx, batch in enumerate(train_dl):
            params.batch_idx_train += 1
            batch_size = len(batch["supervisions"]["text"])
            set_batch_count(model, get_adjusted_batch_count(params))

            try:
                with torch_autocast(enabled=params.use_fp16):
                    loss, loss_info = compute_loss(params=params, model=model, sp=sp, batch=batch, is_training=True)
                tot_loss = (tot_loss * (1 - 1 / params.reset_interval)) + loss_info
                scaler.scale(loss).backward()
                scheduler.step_batch(params.batch_idx_train)
                scaler.step(optimizer)
                scaler.update()
                optimizer.zero_grad()
            except RuntimeError as e:
                if "out of memory" in str(e).lower():
                    logging.warning(f"CUDA OOM at batch {batch_idx}, skipping batch")
                    optimizer.zero_grad()
                    torch.cuda.empty_cache()
                    continue
                raise

            if params.batch_idx_train % params.average_period == 0:
                update_averaged_model(params=params, model_cur=model, model_avg=model_avg)

            if batch_idx % params.log_interval == 0:
                cur_lr = max(scheduler.get_last_lr())
                logging.info(
                    f"Epoch {epoch}/{params.num_epochs}, batch {batch_idx}, "
                    f"loss[{loss_info}], tot_loss[{tot_loss}], bs:{batch_size}, lr:{cur_lr:.2e}, "
                    f"vram:{torch.cuda.max_memory_allocated()//1000000}MB, rss:{_get_rss_mb()}MB"
                )

            del loss, loss_info, batch
            if (batch_idx + 1) % 200 == 0:
                gc.collect()
                _trim_host_memory()

            if params.max_batches_smoke > 0 and batch_idx + 1 >= params.max_batches_smoke:
                logging.info(f"Smoke limit {params.max_batches_smoke} batches reached.")
                break

        train_loss_val = tot_loss["loss"] / max(tot_loss["frames"], 1)
        train_simple_val = tot_loss["simple_loss"] / max(tot_loss["frames"], 1)
        train_pruned_val = tot_loss["pruned_loss"] / max(tot_loss["frames"], 1)
        if train_loss_val < params.best_train_loss:
            params.best_train_loss = train_loss_val
            params.best_train_epoch = epoch

        valid_info, val_wer, val_cer = evaluate_validation(params=params, model=model, sp=sp, valid_dl=valid_dl)
        val_loss_val = valid_info["loss"] / max(valid_info["frames"], 1)
        word_acc = max(0.0, 100.0 - val_wer)
        char_acc = max(0.0, 100.0 - val_cer)

        logging.info(
            f"===> Epoch {epoch} Validation: train_loss={train_loss_val:.4f}, val_loss={val_loss_val:.4f} "
            f"(best_loss={params.best_valid_loss:.4f} @ ep {params.best_valid_epoch}), "
            f"WER={val_wer:.2f}% (WordAcc={word_acc:.2f}%, best_wer={params.best_valid_wer:.2f}% @ ep {params.best_valid_wer_epoch}), "
            f"CER={val_cer:.2f}% (CharAcc={char_acc:.2f}%)"
        )

        if args.max_batches_smoke == 0:
            append_metrics_csv(
                metrics_csv,
                {
                    "epoch": epoch,
                    "train_loss": round(train_loss_val, 5),
                    "train_simple_loss": round(train_simple_val, 5),
                    "train_pruned_loss": round(train_pruned_val, 5),
                    "val_loss": round(val_loss_val, 5),
                    "val_wer_pct": round(val_wer, 2),
                    "val_word_acc_pct": round(word_acc, 2),
                    "val_cer_pct": round(val_cer, 2),
                    "val_char_acc_pct": round(char_acc, 2),
                    "lr": f"{max(scheduler.get_last_lr()):.2e}",
                },
            )

        if tb_writer is not None:
            tb_writer.add_scalar("train/loss", train_loss_val, epoch)
            tb_writer.add_scalar("val/loss", val_loss_val, epoch)
            tb_writer.add_scalar("val/wer", val_wer, epoch)
            tb_writer.add_scalar("val/word_acc", word_acc, epoch)
            tb_writer.add_scalar("val/cer", val_cer, epoch)
            tb_writer.add_scalar("val/char_acc", char_acc, epoch)

        if args.max_batches_smoke == 0:
            save_checkpoint(
                params=params,
                model=model,
                model_avg=model_avg,
                optimizer=optimizer,
                scheduler=scheduler,
                sampler=train_dl.sampler,
                scaler=scaler,
            )

        gc.collect()
        _trim_host_memory()
        if torch.cuda.is_available():
            torch.cuda.empty_cache()

        if params.max_batches_smoke > 0:
            if args.save_smoke_weights:
                torch.save({"model": model.state_dict()}, params.exp_dir / f"epoch-{epoch}.pt")
            logging.info("Smoke test complete!")
            break

        max_wm = float(getattr(params, "max_wall_minutes", 0.0) or 0.0)
        if max_wm > 0.0:
            elapsed_m = (time.time() - train_wall_start) / 60.0
            if elapsed_m >= max_wm and epoch < params.num_epochs:
                logging.info(
                    f"[Wall-Clock Safety Guard] Elapsed {elapsed_m:.1f}m >= {max_wm:.1f}m after epoch {epoch}. "
                    "Stopping cleanly so checkpoint averaging & ONNX export succeed 100% GREEN!"
                )
                break

    logging.info("Streaming Zipformer ASR V2 Fine-tuning complete!")


if __name__ == "__main__":
    main()
