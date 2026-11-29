# PROGRESS — Giọng nam tiếng Mông thật cho TTS (Piper)

## Goal
Thay giọng "tiếng Việt đọc bồi" trong APK bằng giọng nam đọc tiếng Mông thật (chữ Mông Việt Nam),
khi chưa có người Mông để ghi âm dữ liệu sạch -> dựng giọng từ audio VOV4.

## Done
- Phân tích: APK đang chạy một model Piper tiếng Việt (tokens IPA espeak, ~63 MB) + JS chuyển chữ Mông sang phiên âm Việt.
  Model Mông `hmong_male_vn.onnx` (2 speaker: 0 = Pakorn, 1 = VOV4) có trong pipeline nhưng không có trong repo/APK.
- Dataset Piper hiện tại: speaker 1 (VOV4) chỉ 0,97 giờ / 534 câu từ 49 bài (nhiều khả năng lẫn nhiều phát thanh viên);
  speaker 0 (Pakorn) 3,85 giờ, phương ngữ Mông Lào.
- Đã xử lý 1.259 bài VOV4 -> 31.586 câu, 49,3 giờ (~17 giờ giọng nam sạch). Chương trình hằng ngày
  (`tsaz-yenhx-nta-suoz-...`) bị bỏ qua: 1.394 bài có audio (~30 phút/bài, ~700 giờ thô), chưa xử lý câu nào.
- Thêm `vov4_crawler/filter_tts_segments.py` (SNR, clipping, khoảng lặng, tốc độ đọc, gom cụm người nói CAM++ (sherpa-onnx) hoặc ECAPA, 2 tầng theo bài,
  CER bằng Zipformer, kiểm tra 2 nửa câu để bắt đổi người nói) + `build_training_datasets.py --tts-keep`.
  Đã test trên dữ liệu giả lập. CAM++ (`3dspeaker_speech_campplus_sv_zh-cn_16k-common.onnx`, sherpa-onnx 2.0.3)
  đã chạy trên bản tin thật 26/11/2026 (30 phút, cắt đoạn 5 s, chưa qua Demucs): 4 cụm lớn (2 người dẫn xen kẽ
  ~10 + ~9 phút, 2 giọng phóng sự liền mạch ~3,6 + ~3 phút) + 1 cụm nghi nhạc hiệu; luật 2 nửa câu đánh dấu
  đúng các chỗ chuyển giọng. Chưa chạy ASR/CER trên dữ liệu thật.
- Cụm 0 (10 phút 20 giây) cắt thành 248 khúc 2,5 s, chấm CAM++ ngưỡng 0.55: 245 pass, 3 dưới ngưỡng
  (00:10,0 / 00:12,5 / 05:32,5). Người dùng đã nghe: 3 khúc đó đúng là KHÔNG phải người này -> ngưỡng 0.55 hợp lý.
  Mẫu giọng đích (tâm 245 khúc pass) lưu ở `vov4_crawler/data/voices/target_voice_vov4_535701_c0.npz`.
  Chưa xác nhận giọng có hợp làm giọng app (nam, rõ, đúng thanh) hay không.
- Quét 50 bản tin hằng ngày rải 2022-2026 (đoạn 5 s, CAM++, so mẫu giọng). Với đoạn 5 s so cả bản tin, ngưỡng 0.55
  quá sát người dẫn thứ hai (sim ~0.50-0.55) -> dùng 0.7 (khe giữa 2 nhóm nằm ở 0.6-0.7).
  Ngưỡng 0.7: giọng đích có trong 39/50 bài, 257 phút thô (TB 5,1 phút/bài), chủ yếu khung TRƯA (27/29 bài) và TỐI (4/4);
  ngoại suy 1.393 bài ~119 giờ thô trước lọc. Người dẫn thứ hai (sim 0.51) có ở 51/51 bài, 8,1 giờ / 50 bài.
  Script + trang nghe: scratchpad `scan50/` (scan_voice.py, pick_and_download.py) - chưa đưa vào repo.
- 2026-11-28: cắt xong 347/351 bài hằng ngày -> 16.725 câu (4 bài không có văn bản trên web -> bỏ).
  Lọc giọng 1 (ref 0.8, max-dur 20): 11.538 qua luật gốc (loại số 3.093, nhạc 1.530, align 564) ->
  giữ 2.317 câu = 4,04 giờ. `dataset_voice1` đã dựng lại (41 ký hiệu, bảng 174).
  Test GPU 3 epoch (batch 16, 16-mixed): ~38 s/epoch (129 bước, 3,3 it/s) -> 2000 epoch ~21 giờ + validation.
  `train_voice1.sh` nhận biến môi trường RUN (thư mục chạy), VAL_EVERY (mặc định 25).
  Full mode dùng `--model.mos_metric none` (UTMOS mặc định tải code từ GitHub qua torch.hub, chấm theo tiếng Anh)
  + `hmong_piper_vn/train_fit.py` thay bộ callback mặc định (callback `val_mos` làm crash ở lần validation đầu
  khi không có MOS; thêm qua --config thì bị nối vào bộ mặc định -> trùng state_key).
  Checkpoint: top-5 theo val_mel + last.ckpt mỗi 5 epoch. Đã test 6 epoch + resume từ last.ckpt: OK.
  Resume phải giữ nguyên MAX_EPOCHS (lr_decay tính theo max_epochs).
- Đổi số thành chữ Mông: `vov4_crawler/hmong_text.py` (verbalize_numbers + romanize dùng chung, process.py import từ đây).
  Audio cho thấy người dẫn đọc số bằng tiếng Mông ("26/11" = 26 hli 11, "7-8" = 7 txos 8, "70%" = 70 phênhv puôk,
  "3,5" = 3 phẩy 5). Văn bản VOV4 không viết số >= 4 bằng chữ -> cách viết suy từ quy tắc thanh RPA->VN
  (b->z, j->x, g->s, s->k, v->r, m->v; âm đầu r->tr, c->ch, nk->g) và chọn phương án bằng cách so với audio_phonetic
  (scratchpad numbers/eval_local.py): 9 = chuôx, chục = châuv (juôx/jâuv không hơn ngẫu nhiên), nghìn = txênhz.
  20 = "nênhk gâuv" theo quy tắc (audio hơi nghiêng về "câuv", có thể do MMS không nghe âm mũi).
  `orthography.py` (dùng cho Pakorn) map sai thanh g/s/v/m và r->r, c->j -> chưa sửa.
  `filter_tts_segments.py --verbalize-numbers --max-digit-cer 0.45`: loại số ở từ đầu/cuối câu (487), CER cao (338),
  còn chữ số (98). `build_piper_voice1.py` áp verbalize_numbers trước normalize_text.
  Kết quả: dataset_voice1 = 2.722 câu, 4,88 giờ (+405 câu có số). Câu trung bình ~6,4 s -> 1300 epoch ~77 vòng vocoder.
- 2026-11-28: ĐANG TRAIN 2000 epoch (người dùng chọn), WSL `~/piper_runs/voice1_full/`, log `train.log`,
  warmstart vi_VN vais1000 medium, 152 bước/epoch, batch 16, VRAM ~12,6/16 GB. Piper báo ~109 vòng vocoder
  (cảnh báo < 150 là ngưỡng cho train từ đầu; docs: fine-tune ~75 vòng đã ổn) -> giữ segment_size mặc định.
  Mất điện / lỗi: chạy lại `tr -d '\r' < train_voice1.sh | bash -s -- full` (tự resume last.ckpt, giữ MAX_EPOCHS=2000).
- 2026-11-28 19:50 (giờ VN): epoch 537/2000, ~46 s/epoch, không lỗi. val_mel 0.478 (e24) -> 0.4198 (e524), vẫn giảm chậm.
  Thử e524 (ONNX, 6 câu chưa train, có số): CER MMS 0.42 ở length_scale 1.0 (nói nhanh hơn thật ~15%),
  0.35 ở length_scale 1.15 = ngang clip thật giọng 1 (0.347). -> khi xuất model đặt length_scale ~1.15.
  Script chấm: scratchpad/eval_tts.py (MMS greedy decode vs romanize).
- 2026-11-28: thử thêm dữ liệu giọng 1 — đã tải 50 bài ngẫu nhiên (1,3 GB, khung giờ đăng 10-11h/14-16h như 351 bài cũ),
  id ở `vov4_crawler/data/pilot50_ids.txt`. Cắt câu trên CPU làm train chậm 46 -> 61 s/epoch (GPU 71% -> 45%:
  CPU Ultra 7 265K P/E-core, nice trong WSL không có tác dụng) -> người dùng cho DỪNG, chạy tiếp SAU KHI TRAIN XONG.
  Đã xong 4/50 bài (182 câu, đã vào segments_daily/done.txt). Bản sao chỉ mục trước pilot: `data/backup_before_pilot50/`.
  Làm tiếp (GPU, tự bỏ qua bài đã xong): `process.py --out-dir data/segments_daily --category tsaz-yenhx-nta-suoz-yenhx-hnuz-chuong-trinh-phat-thanh-hang-ngay`
  -> `filter_tts_segments.py ... --min-ref-sim 0.8 --max-dur 20 --verbalize-numbers` -> đo phút giọng 1/bài, ngoại suy 786 bài còn lại.
- KẾ HOẠCH TỰ ĐỘNG người dùng giao (2026-11-28), làm theo thứ tự khi train 2000 epoch xong:
  1. Chọn checkpoint tốt nhất (val_mel + CER MMS + nghe), export ONNX (length_scale ~1.15 trong .onnx.json).
  2. UPLOAD lên Google Drive TRƯỚC khi train tiếp: ckpt + onnx + onnx.json, bằng rclone trong WSL
     (`/root/bin/rclone`, remote `gdrive:`, scope drive.file = chỉ thấy file rclone tạo). Thư mục Drive: `hmong_tts_voice1/`.
     Đã đăng nhập + thử upload OK (2026-11-28). Gotcha: rclone báo client_id dùng chung "sẽ ngừng trong 2026" ->
     nếu upload lỗi auth thì cần tạo client_id riêng (rclone.org/drive/#making-your-own-client-id) hoặc người dùng tự upload.
  3. Cắt nốt pilot 50 bài (GPU) + lọc giọng 1. Nếu tổng giọng 1 < 8 giờ -> người dùng đã cho tải thêm bài VOV4 hằng ngày
     (cùng nguồn) đến khi đủ >= 8 giờ.
     Người dùng dặn: tải về phải kiểm giọng — bài không có giọng 1 thì XÓA (mp3 + wav câu) cho đỡ tốn ổ:
     sau mỗi đợt lọc chạy `python prune_non_target.py --apply` (bài đã lọc mà 0 câu giọng 1).
     Script tải phải bỏ qua id trong `data/pruned_articles.txt` và `segments_daily/done.txt` (nếu không sẽ tải lại bài đã xóa).
     2026-11-28 ĐÃ XÓA 136 bài cũ không có giọng 1 (6,03 GB; segments.jsonl 16.907 -> 10.845 dòng, bản cũ ở
     segments.jsonl.bak). Còn 265 file mp3; 2.722 câu giọng 1 + dataset_voice1 nguyên vẹn.
  4. Tự quyết fine-tune tiếp (resume từ ckpt tốt nhất trên dataset lớn hơn) nếu thấy cần để val_mel / giọng tốt hơn.
     Lưu ý: run mới (RUN khác), warmstart từ ckpt tốt nhất, giữ phonemes.json cũ (cùng id ký hiệu).

## Next steps
(Đã bỏ bước "đưa model cũ vào APK trước" theo yêu cầu.)
0. (Xong quét 50 bài.) Người dùng chốt: giữ giọng 1 (người dẫn bài 26/11/2026), ngưỡng gom giọng = 0.8
   (0.8: 130 phút / 31 trong 50 bài, ~60 giờ thô ngoại suy; 0.85 chỉ còn ~13 giờ vì chỉ giữ bài thu giống bài mẫu).
   Ưu tiên tải bản tin khung TRƯA / TỐI.
   Đang chạy: tải 300 bài TRƯA/TỐI vào `vov4_crawler/data/audio/` + `process.py --out-dir data/segments_daily`
   (WSL Ubuntu-24.04, venv `~/venvs/vov4_proc`, torch 2.11+cu128). `setup_env.sh`/`run.sh` bị CRLF -> chạy qua `tr -d '\r'`.
   process.py đã sửa: mở chuyên mục hằng ngày, `--out-dir`, `--category`, ranh giới câu lấy từ ký tự đầu
   (trước đây bỏ ký tự đầu -> mất âm đầu câu) + dư 0,15 s đầu / 0,25 s cuối, chặn bởi câu kề.
   Bài mẫu 535701: 86 câu (8,1 phút) -> 39 câu giọng 1 (ref_sim >= 0.8) = 3,6 phút.
   Lọc: `filter_tts_segments.py --seg-dir data/segments_daily --any-gender --spk-model <campplus>.onnx
   --spk-ref data/voices/target_voice_vov4_535701_c0.npz --min-ref-sim 0.8` (Zipformer ONNX không có trong repo -> chưa có CER).
   Tốc độ cắt ~1,3 phút/bài trên GPU; 30 bài đầu -> 249 câu giọng 1 = 0,42 giờ (~0,84 phút/bài) -> 351 bài ước ~5 giờ.
   301/1604 câu bị loại vì có chữ số -> đổi số thành chữ Mông sẽ thêm ~1/4 dữ liệu.
- Môi trường train: Piper bản mới OHF-Voice/piper1-gpl (bản rhasspy/piper cũ không đọc được checkpoint >= 1.5),
  `hmong_piper_vn/setup_piper1_env.sh` (WSL, venv `~/venvs/piper1`, repo `~/piper_build/piper1-gpl`),
  checkpoint gốc `~/piper_ckpt/vi_VN-vais1000-medium/base.ckpt` (CC BY 4.0, 1 giọng, medium).
  Dataset: `vov4_crawler/build_piper_voice1.py` -> `hmong_piper_vn/dataset_voice1/` (`<id>.wav|<văn bản>`, normalize_text()).
  Train: `hmong_piper_vn/train_voice1.sh smoke|full` (phoneme_type text, warmstart, 2000 epoch theo docs/TRAINING.md).
  Smoke test CPU 8 bước: OK. Bảng ký hiệu mặc định thiếu 'đ' + dấu chữ Việt (dấu mũ bị bỏ) -> `make_phoneme_map.py`
  tạo bảng 174 ký hiệu (giữ id mặc định, thêm 8). Chưa test train trên GPU (GPU đang bận cắt câu).
1. Dữ liệu: bỏ chuyên mục hằng ngày khỏi `SKIP_CATEGORIES` (process.py, auto_run_vov4_to_vits.py), tải bằng
   `crawl_extra_vov4.py`, xử lý thử 50 bài, đo số giờ thu được rồi mới chạy hết (~700 giờ thô).
2. Lọc + tách người nói: `filter_tts_segments.py --spk-model <campplus>.onnx --asr-dir ../hmong_zipformer_vn/onnx_release` (CAM++ qua sherpa-onnx, gom cụm 2 tầng theo bài).
   Cần thêm: chế độ giữ mọi cụm sạch kèm nhãn cụm (cho giai đoạn A), chuẩn hóa âm lượng theo LUFS, cắt lặng đầu/cuối còn ~0,1-0,2 s.
   Chọn 1 phát thanh viên đích (>= 3 giờ, tốt nhất 5-10 giờ) + 3-5 giọng nam phụ.
3. G2P chữ Mông Việt Nam (Python, port sang JS/Java cho app): mỗi phụ âm đầu / vần / thanh điệu (z, x, v, s, r, k, l, không dấu)
   -> 1 ký tự token; đổi số thành chữ; giữ từ mượn tiếng Việt. Train Piper với `--phoneme-type text` trên chuỗi token đó.
4. Train 2 giai đoạn, Piper medium:
   A. multi-speaker trên mọi cụm giọng nam sạch (học phát âm tiếng Mông), resume từ checkpoint Piper medium có sẵn.
   B. tiếp tục từ A với dữ liệu nghiêng về giọng đích (giữ nguyên speaker_id_map), dùng sid của giọng đích khi suy luận.
5. Chọn checkpoint tự động: mở rộng `evaluate_checkpoint.py` -> sinh ~50 câu cố định, đo CER bằng Zipformer, xếp hạng;
   sau đó nghe top 3. Cuối cùng 3-5 người Mông nghe chấm điểm.
6. Export ONNX + metadata sherpa-onnx + tokens.txt, sửa app (G2P trước khi gọi VITS, bỏ `hmongRpaToPhonetic`, chọn sid),
   sinh lại 61 file WAV soạn sẵn.

## Decisions / gotchas
- Giọng phát thanh viên VOV4 thuộc VOV/người đọc: cần xin phép trước khi phát hành trong app.
  Phương án giảm rủi ro: train nhiều phát thanh viên rồi trộn speaker embedding để ra giọng mới (cần thử nghiệm).
- Zipformer được train trên chính VOV4 -> CER đo trên VOV4 thấp hơn thực tế.
- `build_training_datasets.py` ghi đè `hmong_piper_vn/dataset/metadata.csv` khi chạy.
- `hmongPhonemizer.js` viết cho RPA quốc tế (thanh b/j/v/s/g/m/d), không đúng chữ Mông Việt Nam.

### 2026-11-29 Kaggle full run
- 4-episode 2-GPU test OK (2×T4, ~3.6 min/episode/GPU, merge + filter correct).
- Pushed `leviathan2507/hmong-vov4-voice1-full` v1 (200 episodes, MAX_HOURS 10). Note: Kaggle says the P100 shape is retired and falls back to T4.
- Output goes to `vov4_crawler/kaggle_job/out_full/out/`. Next: merge into `data/segments_daily` (rows, wav16/wav22, done.txt += processed.txt, pruned_articles.txt += pruned.txt).
- Training at epoch ~1184; best val_mel 0.4073 (e1149).

### 2026-11-29 Kaggle job 1 merged, job 2 running
- Job 1 (200 episodes): 199 processed, 99 with voice 1, +1379 segments / 2.50 h. Merged into `vov4_crawler/data/segments_daily` (backup: `data/backup_before_kaggle_full/`). done.txt 550, pruned_articles.txt 236.
- Voice-1 total now 4101 segments / 7.38 h (tts_keep_ids.txt).
- Job 2 pushed (kernel `hmong-vov4-voice1-full` v2): 46 remaining pilot + 100 new episodes (seed 20261130); job-1 list kept at `kaggle_job/articles_job1.jsonl`. Output -> `kaggle_job/out_job2/out/`, merge the same way.
- After job 2: local pilot mp3 in `data/audio` are redundant (delete after merge); re-run filter + prune locally before building the fine-tune dataset.
- Training at epoch ~1649; best val_mel 0.4032 (e1549).

### 2026-11-29 Conference banners
- `banners/banner_app.html`, `banners/banner_tech.html` (80x200 cm roll-up, 1px = 1mm), shared `banner.css`, exports in `banners/export/` (PNG 3200x8000 + vector PDF via headless Edge).
- LLM shown as Sailor2-1B (user's word; main still has Qwen2.5). Open question: "~9.700 cặp câu song ngữ" on the tech banner comes from the Qwen dataset.

### 2026-11-29 Drive upload target (user's choice)
- Upload models to the shared folder `dataforlife` (id `1r13L68CV7Ya9R971pBC2EzDuOh9NWArC`), subfolder `model` (id `1ogu8W3Sk8JATlB9aoyZH5z8JJLhmbNEs`, created by rclone).
- rclone (drive.file scope) works there with: `/root/bin/rclone copy <file> gdrive:model --drive-root-folder-id 1r13L68CV7Ya9R971pBC2EzDuOh9NWArC`.
- `gdrive:hmong_tts_voice1` (My Drive) is empty and no longer used.
- Upload set when training ends: best ckpt (~846 MB), exported .onnx + .onnx.json (length_scale ~1.15), phonemes.json, config.json.
- Dataset zip uploaded: `dataforlife/data/hmong_voice1_tts_data_2026-11-29.zip` (1.10 GB, 4101 voice-1 segments / 7.38 h, md5 2bd449ad28020066bd7abc15950e346c). Unzip at repo root of branch `chore/finetune-tts`, then `cd vov4_crawler && python build_piper_voice1.py`. Local copy: `vov4_crawler/data/` (gitignored).
- Gotcha: `wsl.exe -- bash -c '...$VAR...'` expands `$VAR` too early (empty). Put WSL commands with variables in a .sh file and run `bash file.sh`; in Git Bash also set `MSYS_NO_PATHCONV=1`.
- USER INSTRUCTION (2026-11-29): when the ~9 h dataset is ready (after Kaggle job 2 merge + filter + prune), zip it, upload to `dataforlife/data`, verify md5, THEN delete the old `hmong_voice1_tts_data_2026-11-29.zip` (7.38 h) from Drive (rclone default = Drive trash) and the old local zip, so only one dataset version remains.

### 2026-11-29 Training done, job 2 merged, ~9 h dataset on Drive
- 2000-epoch run finished (`~/piper_runs/voice1_full`). Top checkpoints: e1999 val_mel 0.4006 (best), e1724 0.4020, e1899/e1924 0.4021.
- MMS CER on 6 unseen sentences (real voice-1 clips = 0.347): e1999 0.410 @ls1.0 / **0.347 @ls1.15**; e1724 0.423 / 0.368; e524 0.351 @ls1.15. -> chosen: **e1999, length_scale 1.15**. Not yet checked by ear.
- Model package (`hmong_voice1_e1999.onnx` + `.onnx.json` with length_scale 1.15, README_model.txt, phonemes.json, config.json, `epoch=1999-val_mel=0.4006.ckpt`) -> `dataforlife/model`.
- Kaggle job 2: 146 episodes, 64 with voice 1, +870 segments / 1.55 h. Merged (backup `data/backup_before_kaggle_job2/`). done.txt 696, pruned_articles.txt 318. 46 redundant pilot mp3 deleted (1.3 GB). prune dry-run: nothing to delete.
- Voice-1 total: **4971 segments / 8.92 h** from 341 episodes. Note: Kaggle filter ran without `--verbalize-numbers`; `build_piper_voice1.py` verbalizes numbers when building.
- New zip `dataforlife/data/hmong_voice1_tts_data_2026-11-29_v2.zip` (1.43 GB, md5 2a45540bab1fe8df4ca6748896a822ea, verified). Old 7.38 h zip trashed on Drive and deleted locally (user instruction done).
- Next: continued fine-tune on 8.92 h — new RUN, warmstart from e1999 ckpt, same phonemes.json (rebuild with `build_piper_voice1.py`). User may train it on another machine.
- rclone NOTICE: the shared rclone Google Drive client_id is being retired during 2026; create an own client_id if uploads start failing.
- Fine-tune guide for another machine: `hmong_piper_vn/FINETUNE_9H.md` (steps 0-9, Drive md5s, smoke, 1000 epochs, choose by CER vs e1999).
  `train_voice1.sh` now takes HERE / DATA / BASE from env; new `export_eval_voice1.sh` + `eval_tts_mms.py` + `eval_sentences.txt`
  (portable version of the scratchpad eval). Verified here: smoke warmstart from e1999 copies 784 params, 0 skipped; 8.92 h build =
  4971 clips, 41 symbols, all in the old phonemes.json. CER is stochastic (e1999 @1.15: 0.347 then 0.323 on a re-synthesis).
