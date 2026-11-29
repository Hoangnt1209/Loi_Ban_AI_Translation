# Fine-tune tiếp giọng 1 trên bộ 8,92 giờ (chạy trên máy khác)

Tài liệu này viết cho người hoặc Claude Code trên máy mới. Làm lần lượt từ bước 0. Mỗi bước có lệnh kiểm tra:
không đạt thì dừng, tìm nguyên nhân, không bỏ qua.

## Mục tiêu
- Đang có: model `e1999`, train 2000 epoch trên **4,88 giờ** (2.722 câu). val_mel 0.4006.
  CER MMS 0.347 ở length_scale 1.15, bằng clip giọng thật.
- Cần làm: train tiếp từ `e1999` trên **8,92 giờ** (4.971 câu, 341 bài VOV4). Mục tiêu là giọng rõ và tự nhiên hơn.
  Chỉ thay model khi bản mới **không kém hơn** `e1999` (xem bước 7).

## Dữ liệu trên Google Drive, thư mục `dataforlife`
Chủ repo đưa link thư mục. Không ghi link vào repo, vì repo công khai.

| Thư mục | File | Kích thước | md5 |
|---|---|---|---|
| `data/` | `hmong_voice1_tts_data_2026-11-29_v2.zip` | 1,43 GB | `2a45540bab1fe8df4ca6748896a822ea` |
| `model/` | `epoch=1999-val_mel=0.4006.ckpt` | 846 MB | `f9b04e9cc370209c263e63db92890018` |
| `model/` | `phonemes.json` | | `c825f83ff22d31a1b3bbe91cc3079c36` |
| `model/` | `config.json` | | `499e74560a684e0756ef908db3bb1eb1` |
| `model/` | `hmong_voice1_e1999.onnx` (+ `.onnx.json`, length_scale 1.15) | 63 MB | `f0746960235c5fd6fcf100ac5277b949` |
| `model/` | `README_model.txt` | | |

Dữ liệu là audio VOV4, **không công khai**. Không commit wav, zip hay ckpt lên GitHub vì repo là public;
`.gitignore` đã chặn `*.wav`. Muốn đưa giọng này vào bản phát hành thì phải xin phép VOV và phát thanh viên.

## Yêu cầu máy
- GPU NVIDIA **≥ 12 GB VRAM**. Với batch 16, máy cũ dùng khoảng 12,6 GB. Card 8 GB thì đặt `BATCH=8`.
- Linux hoặc **WSL2 Ubuntu** trên Windows. Script mặc định chạy trong WSL; sửa đường dẫn bằng biến môi trường.
- Ổ trống khoảng **30 GB**: venv khoảng 8 GB, zip và dữ liệu giải nén khoảng 3 GB, mỗi ckpt 846 MB (một run giữ 6–7 ckpt).

## 0. Lấy code
```bash
git clone -b chore/finetune-tts https://github.com/Hoangnt1209/Loi_Ban_AI_Translation.git
cd Loi_Ban_AI_Translation
export REPO=$PWD                 # trên WSL nên clone vào ổ Windows, ví dụ /mnt/d/..., để Windows cũng thấy
export HERE=$REPO/hmong_piper_vn
```
Nếu checkout trên Windows, file `.sh` bị CRLF. Chạy dạng `tr -d '\r' < file.sh | bash -s -- <tham số>`.

**Gotcha WSL:** `wsl.exe -- bash -c '...$VAR...'` mở rộng `$VAR` quá sớm nên biến thành rỗng. Cách đúng: viết
lệnh vào một file `.sh` rồi chạy `wsl.exe -d Ubuntu-24.04 -- bash /mnt/.../file.sh`. Trong Git Bash, đặt thêm
`MSYS_NO_PATHCONV=1`.

## 1. Cài môi trường Piper (khoảng 20–30 phút, cần mạng)
```bash
tr -d '\r' < $HERE/setup_piper1_env.sh | bash
```
- Script tạo venv `~/venvs/piper1` (Python 3.11, torch cu128, cu128 chạy được cả RTX 50xx), clone và build
  `~/piper_build/piper1-gpl`, rồi tải ckpt tiếng Việt gốc về `~/piper_ckpt/vi_VN-vais1000-medium/`.
  Ckpt gốc này chỉ cần cho chế độ smoke.
- Kiểm tra: dòng cuối in ra `torch ... cuda True <tên GPU>`.
- Thêm thư viện cho bước chấm MMS (bước 7):
  ```bash
  source ~/venvs/piper1/bin/activate && uv pip install transformers soundfile scipy
  ```

## 2. Tải dữ liệu và model từ Drive, kiểm md5
Claude không tự đăng nhập được Drive của chủ repo. Có 2 cách:
- Chủ repo tải bằng trình duyệt vào thư mục `$REPO/_drive/`.
- Hoặc dùng rclone đã cấu hình sẵn: `rclone copy "gdrive:..." $REPO/_drive`.

Cần 3 file: zip dữ liệu, `epoch=1999-val_mel=0.4006.ckpt` và `phonemes.json`.
```bash
cd $REPO/_drive && md5sum hmong_voice1_tts_data_2026-11-29_v2.zip 'epoch=1999-val_mel=0.4006.ckpt' phonemes.json
```
So với bảng md5 ở trên. Sai thì tải lại.

## 3. Giải nén và dựng dataset
```bash
cd $REPO && unzip -q _drive/hmong_voice1_tts_data_2026-11-29_v2.zip   # giải nén ở gốc repo
cd vov4_crawler && python3 build_piper_voice1.py                       # chỉ cần Python 3 chuẩn
```
**Kiểm tra:** kết quả phải in đúng như sau.
```
[✓] 4971 câu, 8.92 giờ -> .../hmong_piper_vn/dataset_voice1
    41 ký hiệu (NFD) — phải < 256:  !,-.?abcdefghijklmnopqrstuvwxyzđ + 9 dấu kết hợp
```
Khác 4971 câu, hoặc khác 41 ký hiệu, thì dừng lại. Nguyên nhân thường là thiếu file hoặc giải nén sai chỗ.
`metadata.csv` trong repo đang là bản 4,88 giờ; lệnh này sẽ ghi đè nó.

## 4. Chuẩn bị thư mục run, giữ nguyên bảng ký hiệu
```bash
export RUN=$HOME/piper_runs/voice1_ft9h
mkdir -p $RUN ~/piper_ckpt/voice1_e1999
cp $REPO/_drive/phonemes.json $RUN/phonemes.json            # BẮT BUỘC, xem giải thích dưới
cp "$REPO/_drive/epoch=1999-val_mel=0.4006.ckpt" ~/piper_ckpt/voice1_e1999/
export BASE="$HOME/piper_ckpt/voice1_e1999/epoch=1999-val_mel=0.4006.ckpt"
```
Vì sao phải chép `phonemes.json` cũ: model `e1999` học embedding theo đúng id từng ký hiệu trong file này.
Nếu `train_voice1.sh` thấy `$RUN/phonemes.json` chưa có, nó sẽ tự sinh bảng mới, và id có thể lệch.

## 5. Chạy thử (smoke, khoảng 2 phút, CPU)
```bash
mkdir -p $HOME/piper_runs/voice1_ft9h_smoke && cp $RUN/phonemes.json $HOME/piper_runs/voice1_ft9h_smoke/
tr -d '\r' < $HERE/train_voice1.sh | RUN=$HOME/piper_runs/voice1_ft9h_smoke bash -s -- smoke
```
- Đạt khi: không có Traceback, và cuối log in `config: text 174 ký hiệu`.
- Phải thấy dòng `[warmstart] Copied N parameters from .../epoch=1999-...ckpt`. Ckpt e1999 cùng kiến trúc
  nên số tham số bị bỏ qua (`skipped`) phải bằng 0 hoặc rất ít. Nếu thấy khoảng 54 skipped như khi warmstart từ
  vais1000, nghĩa là đang nạp nhầm ckpt.
- Xong thì xoá thư mục `voice1_ft9h_smoke`.

## 6. Train thật
```bash
cat > $HOME/run_ft9h.sh <<EOF
export HERE=$HERE RUN=$RUN BASE="$BASE" MAX_EPOCHS=1000 BATCH=16 VAL_EVERY=25
tr -d '\r' < \$HERE/train_voice1.sh | bash -s -- full 2>&1 | tr '\r' '\n' | grep --line-buffered -v 'it/s\]\$' >> \$RUN/train.log
EOF
nohup bash $HOME/run_ft9h.sh >/dev/null 2>&1 &
```
- **Lần chạy đầu** warmstart từ `BASE`: chỉ nạp trọng số. Optimizer, learning rate và epoch đều bắt đầu lại từ 0.
- **Chạy lại sau khi dừng hoặc mất điện:** gõ đúng lệnh cũ. Script tự tìm `last.ckpt` (ghi mỗi 5 epoch) và resume.
  **Không được đổi `MAX_EPOCHS`** khi resume, vì lr_decay tính theo max_epochs.
- **Vì sao 1000 epoch:** dữ liệu gấp khoảng 1,8 lần (khoảng 310 bước mỗi epoch, trước là 152), nên 1000 epoch có
  số bước tương đương 2000 epoch cũ. Model lại xuất phát từ một giọng đã hội tụ.
- **Thời gian:** trên RTX 5070 Ti, 152 bước mất khoảng 46 s, nên dự kiến khoảng 95 s mỗi epoch, tổng khoảng 26–28 giờ.
  Card yếu hơn thì lâu hơn.
- **Theo dõi:**
  ```bash
  grep -oE 'Epoch [0-9]+' $RUN/train.log | tail -1
  ls $RUN/lightning_logs/version_*/checkpoints/
  nvidia-smi
  ```
  Thư mục checkpoint giữ top-5 theo val_mel, cộng `last.ckpt`. Bình thường GPU khoảng 60°C. Nếu trên 85°C thì
  kiểm tra lại tản nhiệt.
- **Lỗi hết VRAM:** dừng run, đặt `BATCH=8`, xoá `$RUN/lightning_logs` rồi chạy lại từ đầu. Không resume, vì
  batch đã khác.

## 7. Chọn checkpoint
Lưu ý quan trọng: val_mel của run mới **không so được** với 0.4006 của run cũ, vì tập validation khác nhau.
val_mel chỉ dùng để chọn ứng viên **trong** run mới. So với `e1999` thì dùng CER và nghe bằng tai.

```bash
# ví dụ top-3 của run mới + e1999 làm mốc
tr -d '\r' < $HERE/export_eval_voice1.sh | RUN=$RUN bash -s -- 999 974 949 "$BASE"
source ~/venvs/piper1/bin/activate && cd $HERE && python3 eval_tts_mms.py --wav-dir $RUN/eval e999 e999ls e974 e974ls e949 e949ls e1999 e1999ls
```
- `export_eval_voice1.sh` xuất ONNX, rồi đọc 6 câu chưa từng train trong `eval_sentences.txt` ở 2 tốc độ:
  - `e<ep>_*.wav`: tốc độ 1.0.
  - `e<ep>ls_*.wav`: tốc độ 1.15.
- `eval_tts_mms.py` cho mô hình MMS (wav2vec2 CTC của Meta, tải từ Hugging Face khoảng 1,2 GB ở lần chạy đầu) chép lại
  âm thanh thành chữ. Sau đó tính CER so với câu gốc, và chấm thêm 20 clip giọng thật làm mốc.
- **Đọc kết quả:** MMS không thạo tiếng Mông, nên chính giọng thật cũng bị chấm sai khoảng 35%. Chỉ so tương đối:
  CER càng gần mốc "real voice1" càng tốt.
- Kết quả của run cũ để đối chiếu:

  | Model | CER tốc độ 1.0 | CER tốc độ 1.15 |
  |---|---|---|
  | e1999 | 0.41 | 0.32–0.35 |
  | Giọng thật | | 0.347 |

- VITS sinh âm có yếu tố ngẫu nhiên, nên CER dao động khoảng ±0.03 giữa các lần. Nếu hai checkpoint chênh dưới
  0.03, chạy lại `export_eval_voice1.sh` một lần nữa, hoặc quyết bằng tai.
- **Nghe bằng tai** là tiêu chí cuối, chủ repo làm. Ghép các file `e<ep>ls_*.wav` lại để nghe: đúng thanh, không
  nuốt chữ, không rè, đọc số tự nhiên.
- **Quy tắc thay model:** chọn checkpoint mới khi CER ở tốc độ 1.15 không cao hơn e1999 **và** nghe không kém.
  Nếu không đạt thì giữ `e1999`. Khi đó vẫn báo lại số liệu.

## 8. Đóng gói và đưa lên Drive
```bash
EP=999   # checkpoint đã chọn
mkdir -p $RUN/pkg && cp $RUN/eval/e$EP.onnx $RUN/pkg/hmong_voice1_ft9h_e$EP.onnx
python3 - "$RUN/eval/e$EP.onnx.json" "$RUN/pkg/hmong_voice1_ft9h_e$EP.onnx.json" <<'EOF'
import json, sys
d = json.load(open(sys.argv[1], encoding="utf-8")); d["inference"]["length_scale"] = 1.15
json.dump(d, open(sys.argv[2], "w", encoding="utf-8"), ensure_ascii=False, indent=2)
EOF
cp $RUN/phonemes.json $RUN/config.json $RUN/pkg/
cp $RUN/lightning_logs/version_*/checkpoints/epoch=$EP-*.ckpt $RUN/pkg/
cd $RUN/pkg && md5sum *
```
- Trước khi giao, kiểm tra lại tốc độ 1.15 bằng cách đọc một câu (không cần truyền `--length-scale`):
  ```bash
  echo "hlôngr yiêz sôr hâur kôngz nuv tsi tiêk uô lơưr công nghệ." | python3 -m piper -m hmong_voice1_ft9h_e$EP.onnx -f /tmp/t.wav
  ```
- Đưa cả thư mục `pkg/` lên `dataforlife/model` (chủ repo tải lên bằng trình duyệt, hoặc dùng `rclone copy`).
  Viết kèm một `README_model.txt` ngắn: số epoch, val_mel, CER ở 2 tốc độ so với e1999, và mốc CER giọng thật.
- **Không xoá** các file e1999 trên Drive. Chủ repo sẽ quyết sau khi nghe.

## 9. Ghi lại
Thêm một mục vào `PROGRESS.md` ở gốc repo gồm:
- Máy và GPU đã dùng, số epoch, thời gian train.
- Top checkpoint kèm val_mel.
- Bảng CER (run mới, e1999, giọng thật).
- Checkpoint đã chọn, và vì sao.

Chỉ commit PROGRESS.md và các script đã sửa. Không commit wav, ckpt, zip hay `_drive/`.

## Lưu ý cho app
App phải chuẩn hoá chữ **đúng như lúc train** trước khi đưa vào model, nếu không model sẽ đọc sai:
`normalize_text(verbalize_numbers(text))`, hai hàm trong `vov4_crawler/build_piper_voice1.py` và
`vov4_crawler/hmong_text.py`. Với `phoneme_type text`, mỗi ký tự sau khi tách dấu (NFD) là một token.

---

## Câu lệnh mẫu để dán cho Claude Code trên máy mới
> Đọc `hmong_piper_vn/FINETUNE_9H.md` và làm theo từng bước, từ bước 0 đến bước 9. Mình đã tải 3 file từ Drive vào
> `_drive/` (hoặc: link thư mục Drive là ...). Mỗi bước phải chạy lệnh kiểm tra rồi mới sang bước sau. Train chạy nền;
> báo cho mình khi xong, gửi kèm bảng CER và file nghe thử. Không commit dữ liệu hay checkpoint lên GitHub.
