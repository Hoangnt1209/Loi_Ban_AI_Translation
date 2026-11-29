"""Gọi `python -m piper.train` với bộ callback lưu checkpoint không cần val_mos.

Bộ mặc định của piper1-gpl có ModelCheckpoint(monitor="val_mos"); khi train với --model.mos_metric none
(không tải UTMOS từ GitHub), Lightning báo lỗi ở lần validation đầu. Thêm callback qua --config thì bị
NỐI vào bộ mặc định (trùng state_key) nên phải thay hàm _default_callbacks.

python train_fit.py fit <tham số như piper.train>
"""
import sys

from lightning.pytorch.callbacks import ModelCheckpoint

import piper.train.__main__ as piper_main


def _callbacks():
    return [
        # 5 checkpoint tốt nhất theo val_mel (ghi sau mỗi lần validation)
        ModelCheckpoint(
            monitor="val_mel",
            mode="min",
            save_top_k=5,
            filename="epoch={epoch}-val_mel={val_mel:.4f}",
            auto_insert_metric_name=False,
        ),
        # last.ckpt mỗi 5 epoch ở cuối epoch train -> mất điện mất tối đa 5 epoch
        ModelCheckpoint(
            monitor=None,
            save_top_k=1,
            every_n_epochs=5,
            save_on_train_epoch_end=True,
            filename="last",
            enable_version_counter=False,
        ),
    ]


piper_main._default_callbacks = _callbacks
sys.argv = ["piper.train", *sys.argv[1:]]
piper_main.main()
