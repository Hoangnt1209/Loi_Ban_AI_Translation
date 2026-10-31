from pathlib import Path

site_pkg = Path("/home/adaptive/venvs/zipformer_vn/lib/python3.10/site-packages/k2")
site_pkg.mkdir(parents=True, exist_ok=True)

version_py = """__version__ = "1.24.4"
__build_type__ = "Release"
__git_sha1__ = "pytorch-cu128-shim"
__git_date__ = "2026-10-31"
with_cuda = True
"""
(site_pkg / "version.py").write_text(version_py, encoding="utf-8")

init_py = """import torch
import torch.nn.functional as F
from . import version

__version__ = version.__version__
with_cuda = True


class Fsa:
    pass


class DenseFsaVec:
    pass


class SymbolTable:
    def __init__(self, id2sym=None, sym2id=None):
        self._id2sym = id2sym or {}
        self._sym2id = sym2id or {}

    @classmethod
    def from_file(cls, filename):
        id2sym = {}
        sym2id = {}
        with open(filename, "r", encoding="utf-8") as f:
            for line in f:
                parts = line.strip().split()
                if len(parts) >= 2:
                    sym = parts[0]
                    idx = int(parts[1])
                    id2sym[idx] = sym
                    sym2id[sym] = idx
        return cls(id2sym, sym2id)

    def __getitem__(self, key):
        if isinstance(key, int):
            return self._id2sym[key]
        return self._sym2id[key]

    def __contains__(self, key):
        if isinstance(key, int):
            return key in self._id2sym
        return key in self._sym2id

    def get(self, key, default=None):
        try:
            return self[key]
        except KeyError:
            return default

    @property
    def ids(self):
        return list(self._id2sym.keys())

    @property
    def symbols(self):
        return list(self._sym2id.keys())


class RaggedShape:
    def __init__(self, row_splits_tensor):
        self._row_splits = row_splits_tensor

    def row_splits(self, axis=1):
        return self._row_splits


class RaggedTensor:
    def __init__(self, data, values=None, device=None):
        if isinstance(data, RaggedTensor):
            self._rows = [list(r) for r in data._rows]
            self.device = device or data.device
        elif isinstance(data, torch.Tensor):
            self._rows = [list(r) for r in data.tolist()]
            self.device = device or data.device
        elif isinstance(data, list):
            self._rows = [list(r) for r in data]
            self.device = device or torch.device("cpu")
        else:
            raise TypeError(f"Unsupported RaggedTensor input: {type(data)}")
        self.dtype = torch.int32
        self._rebuild_cache()

    def _rebuild_cache(self):
        lengths = [len(r) for r in self._rows]
        splits = [0]
        for l in lengths:
            splits.append(splits[-1] + l)
        self._row_splits = torch.tensor(splits, dtype=torch.int32, device=self.device)
        flat = [item for r in self._rows for item in r]
        self.values = torch.tensor(flat, dtype=torch.int32, device=self.device)
        self.shape = RaggedShape(self._row_splits)
        self.dim0 = len(self._rows)
        self.num_axes = 2

    def tot_size(self, axis=0):
        if axis == 0:
            return self.dim0
        return self.values.numel()

    def to(self, device):
        return RaggedTensor(self._rows, device=device)

    def pad(self, mode="constant", padding_value=0):
        max_len = max((len(r) for r in self._rows), default=0)
        padded = [
            r + [padding_value] * (max_len - len(r))
            for r in self._rows
        ]
        return torch.tensor(padded, dtype=torch.int64, device=self.device)

    def tolist(self):
        return [list(r) for r in self._rows]


class _RaggedOps:
    @staticmethod
    def cat(tensors, axis=0):
        device = tensors[0].device
        if axis == 0:
            rows = []
            for t in tensors:
                rows.extend(t._rows)
            return RaggedTensor(rows, device=device)
        elif axis == 1:
            num_rows = tensors[0].dim0
            rows = []
            for i in range(num_rows):
                row = []
                for t in tensors:
                    row.extend(t._rows[i])
                rows.append(row)
            return RaggedTensor(rows, device=device)
        else:
            raise ValueError(f"Unsupported axis: {axis}")


ragged = _RaggedOps()


def swoosh_l(x: torch.Tensor) -> torch.Tensor:
    return F.softplus(x - 4.0) - 0.08 * x - 0.035


def swoosh_l_forward(x: torch.Tensor) -> torch.Tensor:
    with torch.no_grad():
        return F.softplus(x - 4.0) - 0.08 * x - 0.035


def swoosh_l_forward_and_deriv(x: torch.Tensor):
    with torch.no_grad():
        y = F.softplus(x - 4.0) - 0.08 * x - 0.035
        deriv = torch.sigmoid(x - 4.0) - 0.08
        return y, deriv


def swoosh_r(x: torch.Tensor) -> torch.Tensor:
    return F.softplus(x - 1.0) - 0.08 * x - 0.313261687


def swoosh_r_forward(x: torch.Tensor) -> torch.Tensor:
    with torch.no_grad():
        return F.softplus(x - 1.0) - 0.08 * x - 0.313261687


def swoosh_r_forward_and_deriv(x: torch.Tensor):
    with torch.no_grad():
        y = F.softplus(x - 1.0) - 0.08 * x - 0.313261687
        deriv = torch.sigmoid(x - 1.0) - 0.08
        return y, deriv
"""
(site_pkg / "__init__.py").write_text(init_py, encoding="utf-8")
print("Installed k2 shim successfully at", site_pkg)

model_py = Path("/home/adaptive/zipformer_hmong_vn_work/icefall/egs/librispeech/ASR/zipformer/model.py")
text = model_py.read_text(encoding="utf-8")

old_block = """        with torch_autocast(enabled=False):
            simple_loss, (px_grad, py_grad) = k2.rnnt_loss_smoothed(
                lm=lm.float(),
                am=am.float(),
                symbols=y_padded,
                termination_symbol=blank_id,
                lm_only_scale=lm_scale,
                am_only_scale=am_scale,
                boundary=boundary,
                reduction="sum",
                return_grad=True,
            )

        # ranges : [B, T, prune_range]
        ranges = k2.get_rnnt_prune_ranges(
            px_grad=px_grad,
            py_grad=py_grad,
            boundary=boundary,
            s_range=prune_range,
        )

        # am_pruned : [B, T, prune_range, encoder_dim]
        # lm_pruned : [B, T, prune_range, decoder_dim]
        am_pruned, lm_pruned = k2.do_rnnt_pruning(
            am=self.joiner.encoder_proj(encoder_out),
            lm=self.joiner.decoder_proj(decoder_out),
            ranges=ranges,
        )

        # logits : [B, T, prune_range, vocab_size]

        # project_input=False since we applied the decoder's input projections
        # prior to do_rnnt_pruning (this is an optimization for speed).
        logits = self.joiner(am_pruned, lm_pruned, project_input=False)

        with torch_autocast(enabled=False):
            pruned_loss = k2.rnnt_loss_pruned(
                logits=logits.float(),
                symbols=y_padded,
                ranges=ranges,
                termination_symbol=blank_id,
                boundary=boundary,
                reduction="sum",
            )"""

new_block = """        import torchaudio

        am_proj = self.joiner.encoder_proj(encoder_out).unsqueeze(2)
        lm_proj = self.joiner.decoder_proj(decoder_out).unsqueeze(1)
        logits = self.joiner(am_proj, lm_proj, project_input=False)

        targets_int32 = y_padded.to(device=encoder_out.device, dtype=torch.int32).contiguous()
        logit_lengths_int32 = encoder_out_lens.to(device=encoder_out.device, dtype=torch.int32).contiguous()
        target_lengths_int32 = y_lens.to(device=encoder_out.device, dtype=torch.int32).contiguous()

        with torch_autocast(enabled=False):
            simple_logits = (am.float().unsqueeze(2) + lm.float().unsqueeze(1)).contiguous()
            simple_loss = torchaudio.functional.rnnt_loss(
                logits=simple_logits,
                targets=targets_int32,
                logit_lengths=logit_lengths_int32,
                target_lengths=target_lengths_int32,
                blank=blank_id,
                reduction="sum",
            )
            pruned_loss = torchaudio.functional.rnnt_loss(
                logits=logits.float().contiguous(),
                targets=targets_int32,
                logit_lengths=logit_lengths_int32,
                target_lengths=target_lengths_int32,
                blank=blank_id,
                reduction="sum",
            )"""

if old_block in text:
    model_py.write_text(text.replace(old_block, new_block), encoding="utf-8")
    print("Patched model.py with torchaudio.functional.rnnt_loss")
elif "torchaudio.functional.rnnt_loss" in text:
    print("model.py already patched")
else:
    raise RuntimeError("Could not find target block in model.py")

