import io
import pyarrow.parquet as pq
import soundfile as sf

p = "/mnt/c/Users/Admin/.gemini/antigravity/brain/da9f5131-506e-46d4-8ca3-e8432970c055/scratch/thaikami.parquet"
t = pq.read_table(p)
print("Columns:", t.column_names, "Rows:", t.num_rows)
for i in range(6):
    a = t["audio"][i].as_py()
    b = a["bytes"]
    print(f"  [{i}] {t['audio_name'][i].as_py()} (len={len(b)}, head={b[:12]}): {t['text'][i].as_py()[:90]}")
