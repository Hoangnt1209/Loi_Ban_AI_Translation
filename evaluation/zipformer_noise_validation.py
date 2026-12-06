"""Compare acoustic checkpoints on the same development cuts inside the icefall WSL environment."""
import argparse
import hashlib
import json
import sys
from tempfile import TemporaryDirectory
from pathlib import Path

sys.path.insert(0, str(Path(__file__).resolve().parents[1] / "hmong_zipformer_vn"))
import train_zipformer_v2 as trainer


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    trainer.LibriSpeechAsrDataModule.add_arguments(parser)
    parser.add_argument("--checkpoint", type=Path, action="append", required=True)
    parser.add_argument("--midpoint-parent", type=Path, help="Evaluate the midpoint with this initialization in memory.")
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--noise-snr", type=float)
    parser.add_argument("--right-padding",type=int,default=50,
                        help="Number of zero feature frames to append before encoder evaluation.")
    parser.add_argument("--waveform-silence",action="store_true",
                        help="Fill the tail of each individual item with filterbanks measured on digital silence.")
    parser.add_argument("--training-probe",type=Path,help="Decode only a subset of the training manifest for curriculum selection.")
    args = parser.parse_args()
    if args.right_padding < 0:
        parser.error("--right-padding must be nonnegative")
    sp = trainer.spm.SentencePieceProcessor(model_file=str(
        Path(trainer.__file__).parent / "data/lang_bpe_300/bpe.model"))
    params = trainer.get_params()
    # Use the single chunk and left context used for the mobile export.
    params.chunk_size = "16"
    params.left_context_frames = "128"
    params.blank_id = sp.piece_to_id("<blk>")
    params.vocab_size = sp.get_piece_size()
    base = Path(args.manifest_dir)
    cuts = trainer.CutSet.from_file(base / "cuts_DEV.jsonl.gz").to_eager()
    training = list(trainer.CutSet.from_file(base / "cuts_S.jsonl.gz"))
    texts = {c.supervisions[0].text.casefold().strip() for c in training}
    def article(c):
        return c.id.removeprefix("e1999_").rsplit("_", 1)[0]
    articles = {article(c) for c in training}
    kept = [c for c in cuts if article(c) not in articles and c.supervisions[0].text.casefold().strip() not in texts]
    if args.training_probe:
        kept=list(trainer.CutSet.from_file(args.training_probe))
        allowed={c.id:c.supervisions[0].text for c in training}
        assert all(allowed.get(c.id)==c.supervisions[0].text for c in kept)
    assert kept
    args.return_cuts = True
    data = trainer.LibriSpeechAsrDataModule(args)
    report = {"chunk_size": 16, "left_context_frames": 128, "seed": 42,
              "right_padding": args.right_padding,
              "train_cuts": len(training), "dev_before_screen": len(cuts),
              "dev_after_screen": len(kept), "speaker_independence_verified": False,
              "gate": "Advance only if both WER and CER improve on base. Deployment requires separate noisy and speaker-disjoint evaluation.",
              "checkpoints": []}
    scratch = TemporaryDirectory()
    silence = None
    if args.waveform_silence:
        import numpy as np
        from lhotse import Fbank, FbankConfig
        features = Fbank(FbankConfig(num_mel_bins=80)).extract(np.zeros(16000,dtype=np.float32),16000)
        assert np.isfinite(features).all() and np.allclose(features,features[0])
        silence = trainer.torch.from_numpy(features[0].copy()).cuda()
        report["silence_feature_range"] = [float(features.min()),float(features.max())]
    if args.training_probe:
        report["scope"]="Training pool only; excluded from development metrics."
        report["training_probe_rows"]=len(kept)
        del report["dev_before_screen"],report["dev_after_screen"],report["gate"]
    if args.noise_snr is not None:
        from lhotse import Recording, Fbank, FbankConfig
        sources = json.loads(Path(__file__).with_name("noisy_scenes.json").read_text())["noise_sources"]
        directory = Path(trainer.__file__).parents[1] / "vov4_crawler/data/asr_v3_broader/recorded_noise_esc50"
        tracks = []
        for source in sources:
            path = directory / source["filename"]
            assert hashlib.sha256(path.read_bytes()).hexdigest() == source["sha256"]
            tracks.append(Recording.from_file(path).resample(16000).to_cut())
        mixed = []
        for index, cut in enumerate(kept):
            noise = tracks[index % len(tracks)]
            while noise.duration < cut.duration:
                noise = noise.append(noise)
            noisy = cut.drop_features().mix(noise.truncate(duration=cut.duration), snr=args.noise_snr)
            mixed.append(noisy.with_id(cut.id))
        kept = list(trainer.CutSet.from_cuts(mixed).compute_and_store_features(
            Fbank(FbankConfig(num_mel_bins=80)), storage_path=scratch.name))
        report.update(snr_db=args.noise_snr, noise_sources=sources)
    for checkpoint in args.checkpoint:
        trainer.fix_random_seed(42)
        model = trainer.get_model(params)
        state = trainer.torch.load(checkpoint, map_location="cpu", weights_only=False)
        if args.midpoint_parent:
            parent = trainer.torch.load(args.midpoint_parent, map_location="cpu", weights_only=False)["model"]
            assert parent.keys() == state["model"].keys()
            for name, value in state["model"].items():
                if value.is_floating_point():
                    value.lerp_(parent[name], 0.5)
            report["midpoint_parent"] = str(args.midpoint_parent)
            del parent
        model.load_state_dict(state["model"], strict=True)
        del state
        model.cuda().eval()
        rows = []
        with trainer.torch.inference_mode():
            eval_cuts = trainer.CutSet.from_cuts(kept)
            if len(kept) < 10 and args.noise_snr is None:
                from lhotse.dataset import K2SpeechRecognitionDataset, SimpleCutSampler
                dataset = K2SpeechRecognitionDataset(return_cuts=True)
                batches = (dataset[batch] for batch in SimpleCutSampler(eval_cuts, max_duration=args.max_duration))
            else:
                batches = data.valid_dataloaders(eval_cuts)
            for batch in batches:
                features = batch["inputs"].cuda()
                lengths = batch["supervisions"]["num_frames"].cuda()
                padded = trainer.torch.nn.functional.pad(features, (0, 0, 0, args.right_padding))
                if silence is not None:
                    tail = trainer.torch.arange(padded.shape[1],device=padded.device)[None,:] >= lengths[:,None]
                    padded = trainer.torch.where(tail[:,:,None],silence,padded)
                encoded, lens = model.forward_encoder(padded, lengths + args.right_padding)
                hypotheses = sp.decode(trainer.greedy_search_batch(model, encoded, lens))
                for cut, ref, hyp in zip(batch["supervisions"]["cut"], batch["supervisions"]["text"], hypotheses, strict=True):
                    rows.append(dict(id=cut.id, reference=ref, hypothesis=hyp))
        assert len({r["id"] for r in rows}) == len(kept)
        metrics = {}
        for name, split in [("wer", str.split), ("cer", list)]:
            errors = sum(trainer.edit_distance(split(r["reference"]), split(r["hypothesis"])) for r in rows)
            total = sum(len(split(r["reference"])) for r in rows)
            metrics[name] = 100 * errors / total
        report["checkpoints"].append(dict(path=str(checkpoint), **metrics, rows=rows))
        print(checkpoint, metrics, flush=True)
        args.output.write_text(json.dumps(report, ensure_ascii=False, indent=2), encoding="utf8")
    scratch.cleanup()


if __name__ == "__main__":
    main()
