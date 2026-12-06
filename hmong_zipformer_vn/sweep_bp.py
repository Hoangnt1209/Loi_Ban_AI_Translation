import sys, numpy as np
from pathlib import Path
sys.path.insert(0, "hmong_zipformer_vn")
import eval_asr_v4_all as ev
from eval_asr_v6_full10 import simulate_phone_mic
from stress_test_asr_all_conditions import make_recognizer, eval_items, eval_hallucination, SR

base = ev.load_json_fixture("asr_caobang_voices/episode_disjoint_fixture.json") + ev.load_json_fixture("asr_v3_pilot/market_holdout_fixture.json")
rng = np.random.default_rng(2026)
phone = [(c, simulate_phone_mic(w, rng=rng), r) for c, w, r in base]
esc_paths = sorted(ev.ESC50_DIR.glob("*.wav"))[:10]
halluc = [(f"sil_{i}", np.zeros(SR * 4, dtype=np.float32)) for i in range(5)]
halluc += [(f"wn_{i}", np.clip(rng.standard_normal(SR * 4).astype(np.float32) * 0.01 * (i + 1), -0.9, 0.9)) for i in range(5)]
halluc += [(f"esc_{p.stem}", ev.load_wav16(p)[:SR * 5]) for p in esc_paths]
cb69 = ev.load_wav16(Path(r"C:\Users\Admin\AppData\Local\MongLinkRecorder\data\ban-thu\CB-57f04a543df7532860a9\READ_CORE_069.wav"))
pad = np.zeros(int(SR * 0.4), dtype=np.float32)

mdir = Path("hmong_zipformer_vn/onnx_release_v6_avg234")
lm = "hmong_zipformer_vn/rnn_lm_mvn_bpe300_v2/mvn_rnn_lm_v2.int8.onnx"
for bp in [0.0, 0.25, 0.4, 0.5, 0.7, 1.0]:
    rec = make_recognizer(mdir, lm=lm, lm_scale=0.18, bp=bp, num_threads=8)
    rc = eval_items(rec, base)
    rp = eval_items(rec, phone)
    rh = eval_hallucination(rec, halluc)
    st = rec.create_stream()
    st.accept_waveform(SR, np.concatenate([cb69, pad]))
    st.input_finished()
    while rec.is_ready(st):
        rec.decode_stream(st)
    h69 = rec.get_result(st).strip()
    sil_hits = sum(1 for s in rh["samples"] if s["id"].startswith("sil_"))
    print(f"bp={bp:.2f} | clean={rc['wer']:5.2f}% | phone={rp['wer']:5.2f}% (len={rp['len_ratio']:.2f}) | halluc={rh['false_triggers']}/20 (sil={sil_hits}/5, w={rh['halluc_words']}) | CB69={h69}", flush=True)
