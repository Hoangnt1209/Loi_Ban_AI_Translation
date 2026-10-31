"""Chuẩn bị BPE Tokenizer (300 tokens, Chữ Mông Việt Nam) và Lhotse Fbank CutSets (80-dim)
cho huấn luyện Streaming Zipformer ASR từ:
  - Pakorn (Nam, đã chuyển sang Chữ Mông Việt Nam)
  - VOV4 (Đa giọng Nam + Nữ, Chữ Mông Việt Nam, đã tách nhạc)
Có kèm Speed Perturbation (0.9x, 1.0x, 1.1x) để tăng gấp 3 dữ liệu âm học.
"""
import json
import os
import random
import sentencepiece as spm
from lhotse import CutSet, Fbank, FbankConfig, Recording, RecordingSet, SupervisionSegment, SupervisionSet

HERE = os.path.dirname(os.path.abspath(__file__))
MANIFEST_IN = os.path.join(HERE, "dataset", "manifests.jsonl")
LANG_DIR = os.path.join(HERE, "data", "lang_bpe_300")
FBANK_DIR = os.path.expanduser("~/zipformer_hmong_vn_work/fbank")


def build_bpe(recs, vocab_size=300):
    os.makedirs(LANG_DIR, exist_ok=True)
    corpus_path = os.path.join(LANG_DIR, "corpus.txt")
    with open(corpus_path, "w", encoding="utf-8") as f:
        for r in recs:
            f.write(r["text"] + "\n")

    model_prefix = os.path.join(LANG_DIR, "bpe")
    spm.SentencePieceTrainer.train(
        input=corpus_path,
        model_prefix=model_prefix,
        vocab_size=vocab_size,
        model_type="bpe",
        character_coverage=1.0,
        bos_id=-1,
        eos_id=-1,
        unk_id=2,
        user_defined_symbols=["<blk>", "<sos/eos>"],
    )

    sp = spm.SentencePieceProcessor()
    sp.load(model_prefix + ".model")
    with open(os.path.join(LANG_DIR, "tokens.txt"), "w", encoding="utf-8") as f:
        for i in range(sp.get_piece_size()):
            f.write(f"{sp.id_to_piece(i)} {i}\n")
    print(f"[✓] Đã tạo BPE Tokenizer Chữ Mông Việt Nam ({sp.get_piece_size()} tokens) tại {LANG_DIR}")


def build_fbank(recs):
    os.makedirs(FBANK_DIR, exist_ok=True)
    recordings, supervisions = [], []
    for r in recs:
        uid = r["id"]
        wav_path = r["wav"]
        if not os.path.exists(wav_path):
            continue
        rec = Recording.from_file(wav_path, recording_id=uid).resample(16000)
        recordings.append(rec)
        supervisions.append(
            SupervisionSegment(
                id=uid,
                recording_id=uid,
                start=0.0,
                duration=rec.duration,
                text=r["text"],
                language="hmn-VN",
                speaker=r["speaker"],
            )
        )

    rec_set = RecordingSet.from_recordings(recordings)
    sup_set = SupervisionSet.from_segments(supervisions)
    cuts = CutSet.from_manifests(recordings=rec_set, supervisions=sup_set).trim_to_supervisions()

    # Chia Train (95%) / Dev (5%) cố định seed để đánh giá chính xác
    cuts_list = list(cuts)
    random.Random(42).shuffle(cuts_list)
    n_val = max(50, int(len(cuts_list) * 0.05))
    val_cuts = CutSet.from_cuts(cuts_list[:n_val])
    train_cuts = CutSet.from_cuts(cuts_list[n_val:])

    # Speed perturbation 0.9x, 1.0x, 1.1x cho tập Train (nhân 3 dữ liệu)
    train_cuts = train_cuts + train_cuts.perturb_speed(0.9) + train_cuts.perturb_speed(1.1)

    extractor = Fbank(FbankConfig(num_mel_bins=80))
    print(f"[*] Trích xuất 80-dim Fbank cho Val ({len(val_cuts)} cuts) & Train ({len(train_cuts)} cuts sau speed perturb)...")
    val_cuts = val_cuts.compute_and_store_features(
        extractor=extractor,
        storage_path=os.path.join(FBANK_DIR, "feats_dev"),
        num_jobs=4,
    )
    train_cuts = train_cuts.compute_and_store_features(
        extractor=extractor,
        storage_path=os.path.join(FBANK_DIR, "feats_train"),
        num_jobs=4,
    )

    val_cuts.to_file(os.path.join(FBANK_DIR, "cuts_DEV.jsonl.gz"))
    train_cuts.to_file(os.path.join(FBANK_DIR, "cuts_S.jsonl.gz"))
    print(f"[✓] Hoàn tất Lhotse manifests tại {FBANK_DIR}")


def main():
    recs = [json.loads(l) for l in open(MANIFEST_IN, encoding="utf-8") if l.strip()]
    print(f"[*] Tổng số câu đưa vào chuẩn bị ASR: {len(recs)}")
    build_bpe(recs, vocab_size=300)
    build_fbank(recs)


if __name__ == "__main__":
    main()

