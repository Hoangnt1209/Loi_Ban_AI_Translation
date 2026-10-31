"""Tạo trang web nghe thử trực tiếp các câu đã cắt từ VOV4 để kiểm chứng độ khớp Voice == Text."""
import html
import json
import os

HERE = os.path.dirname(os.path.abspath(__file__))
SEG_FILE = os.path.join(HERE, "data", "segments", "segments.jsonl")
OUT_HTML = os.path.join(HERE, "preview_segments.html")

rows = []
if os.path.exists(SEG_FILE):
    for line in open(SEG_FILE, encoding="utf-8"):
        if line.strip():
            rows.append(json.loads(line))

cards = []
for i, r in enumerate(rows, 1):
    sid = r["id"]
    w16 = f"data/segments/wav16/{sid}.wav"
    w22 = f"data/segments/wav22/{sid}.wav"
    has_22 = os.path.exists(os.path.join(HERE, w22))
    g_str = "👨 Giọng Nam" if r.get("gender") == "male" else ("👩 Giọng Nữ" if r.get("gender") == "female" else "❓")
    f0_str = f" ({r.get('f0_hz', 0):.0f}Hz)" if r.get("f0_hz") else ""
    if r.get("tts_male_ok"):
        badge = f'<span class="badge ok">{g_str}{f0_str} • Piper TTS (Spk 1) + ASR</span>'
    elif r.get("tts_ok"):
        badge = f'<span class="badge fem">{g_str}{f0_str} • Chỉ Zipformer ASR</span>'
    else:
        badge = f'<span class="badge asr">{g_str}{f0_str} • Chỉ ASR (Đã tách nhạc nền)</span>'
    cards.append(f"""
    <div class="card">
      <div class="header">
        <div>
          <strong>#{i:02d} — {sid}</strong>
          <span class="meta">[{r['start']:.2f}s → {r['end']:.2f}s | {r['duration']:.1f}s]</span>
          <span class="score">Điểm khớp: {r['score']:.2f}</span>
        </div>
        {badge}
      </div>
      <div class="text-main">{html.escape(r['text'])}</div>
      <div class="compare">
        <div><span class="lbl">Âm vị từ Text (T):</span> <code>{html.escape(r['text_norm'])}</code></div>
        <div><span class="lbl">Máy nghe từ Audio (A):</span> <code>{html.escape(r.get('audio_phonetic', ''))}</code></div>
      </div>
      <div class="players">
        <div class="player-box">
          <span>🎤 Giọng đã tách nhạc (16kHz - dùng cho ASR):</span>
          <audio controls preload="none" src="{w16}"></audio>
        </div>
        {f'<div class="player-box"><span>🔊 Audio gốc 22.05kHz (dùng cho Piper TTS):</span><audio controls preload="none" src="{w22}"></audio></div>' if has_22 else ''}
      </div>
    </div>
    """)

html_doc = f"""<!DOCTYPE html>
<html lang="vi">
<head>
<meta charset="utf-8">
<title>Kiểm chứng độ khớp Voice == Text (VOV4 Tiếng Mông)</title>
<style>
  body {{ font-family: system-ui, -apple-system, sans-serif; background: #0f172a; color: #e2e8f0; max-width: 980px; margin: 24px auto; padding: 0 16px; }}
  h1 {{ color: #38bdf8; margin-bottom: 6px; }}
  .summary {{ background: #1e293b; padding: 14px 18px; border-radius: 10px; margin-bottom: 20px; border: 1px solid #334155; }}
  .card {{ background: #1e293b; border: 1px solid #334155; border-radius: 10px; padding: 16px; margin-bottom: 14px; }}
  .header {{ display: flex; justify-content: space-between; align-items: center; margin-bottom: 10px; }}
  .meta {{ color: #94a3b8; margin-left: 10px; font-size: 14px; }}
  .score {{ background: #065f46; color: #a7f3d0; padding: 2px 8px; border-radius: 6px; font-size: 13px; margin-left: 8px; }}
  .badge {{ padding: 4px 10px; border-radius: 999px; font-size: 12px; font-weight: 600; }}
  .badge.ok {{ background: #0284c7; color: #e0f2fe; }}
  .badge.fem {{ background: #7c3aed; color: #ede9fe; }}
  .badge.asr {{ background: #b45309; color: #fef3c7; }}
  .text-main {{ font-size: 18px; font-weight: 600; color: #f8fafc; margin-bottom: 10px; line-height: 1.45; }}
  .compare {{ background: #0f172a; padding: 10px 12px; border-radius: 8px; font-size: 13px; margin-bottom: 12px; line-height: 1.6; }}
  .lbl {{ color: #94a3b8; display: inline-block; width: 175px; }}
  code {{ color: #38bdf8; font-family: Consolas, monospace; word-break: break-all; }}
  .players {{ display: flex; gap: 20px; flex-wrap: wrap; align-items: center; }}
  .player-box {{ display: flex; flex-direction: column; gap: 4px; font-size: 13px; color: #cbd5e1; }}
  audio {{ height: 36px; width: 320px; }}
</style>
</head>
<body>
  <h1>🎧 Bảng Nghe Thử & Đối Chiếu Voice == Text (VOV4 Mông)</h1>
  <div class="summary">
    Tổng số câu vượt qua bộ lọc nghiêm ngặt (không ngắt nhạc giữa câu, điểm khớp âm vị ≥ 0.80): <strong>{len(rows)} câu</strong>
    (tổng thời lượng: <strong>{sum(r['duration'] for r in rows):.1f} giây</strong>).<br>
    Bài gốc hoàn chỉnh: <audio controls preload="none" src="data/audio/533159_0.mp3" style="vertical-align: middle; height: 30px; margin-top: 6px;"></audio>
  </div>
  {''.join(cards)}
</body>
</html>
"""

with open(OUT_HTML, "w", encoding="utf-8") as f:
    f.write(html_doc)
print(f"[✓] Đã tạo {OUT_HTML} ({len(rows)} câu)")

