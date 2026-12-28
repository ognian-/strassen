"""LVI. Price the new 15-product presentations beyond the old 184."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..fiftyfour.fivepairs import price
from ..fiftyfour.release import unpack
from ..fortyseven.common import get
from .twoslots import lower

REQUIRES = ("sevenlabels",)

# As in twoslots, x,y read demanded masks from sources or the two slots.
# p takes the product index and immediate output mask. s adds the slots.
ORDER = [
    ("x", 0, 8, 64),
    ("p", 0, 7, 8),
    ("x", 0, 1, 2),
    ("x", 0, 3, 64),
    ("x", 0, 67, 128),
    ("p", 0, 9, 6),
    ("x", 0, 32, 256),
    ("p", 0, 13, 8),
    ("x", 0, 1, 8),
    ("y", 1, 2, 4),
    ("p", 0, 0, 32),
    ("x", 0, 16, 32),
    ("p", 1, 4, 18),
    ("x", 0, 48, 4),
    ("y", 1, 16, 32),
    ("y", 1, 48, 128),
    ("p", 0, 5, 34),
    ("y", 1, 176, 256),
    ("x", 0, 4, 32),
    ("p", 1, 3, 32),
    ("x", 1, 2, 16),
    ("x", 0, 36, 18),
    ("p", 1, 2, 1),
    ("y", 1, 16, 32),
    ("p", 0, 6, 2),
    ("x", 0, 4, 256),
    ("y", 1, 64, 256),
    ("p", 0, 11, 1),
    ("x", 0, 128, 256),
    ("y", 1, 2, 8),
    ("y", 1, 10, 16),
    ("p", 0, 14, 128),
    ("y", 1, 26, 128),
    ("y", 0, 154, 1),
    ("y", 0, 155, 64),
    ("p", 0, 10, 73),
    ("x", 0, 16, 256),
    ("p", 0, 12, 0),
    ("y", 1, 154, 8),
    ("p", 1, 1, 48),
    ("s", 0, 0, 9),
    ("x", 1, 16, 128),
    ("p", 1, 8, 0),
    ("s", 0, 0, 192),
]


def audit(w):
    regs = [None, None]
    used = []
    outputs = [0] * 8
    add = inner = push = 0
    units = {(s, 1 << i) for s in ("x", "y") for i in range(9)}
    for s, k, u, v in ORDER:
        allowed = units | set(regs)
        if s in ("x", "y"):
            assert {(s, u), (s, v)} <= allowed
            regs[k] = (s, u ^ v)
            add += 1
            continue
        if s == "p":
            x, y, _ = w[u]
            assert {("x", x), ("y", y)} <= allowed
            used.append(u)
            mask = 1 << u
        else:
            assert s == "s" and regs[0][0] == regs[1][0] == "p"
            mask = regs[0][1] ^ regs[1][1]
            inner += 1
        regs[k] = ("p", mask)
        push += v.bit_count()
        for i in range(8):
            if v >> i & 1:
                outputs[i] ^= mask
    assert sorted(used) == list(range(15))
    assert outputs == [
        sum((z >> i & 1) << j for j, (_, _, z) in enumerate(w)) for i in range(8)
    ]
    assert add + inner + push - 8 == 44
    return add, inner, push, ORDER


def run(times, inputs):
    S = get("sevenlabels", inputs)["packed"]
    W = [unpack(t) for d, *t in S if d == 7]
    assert len(W) == 138
    witness = audit(W[51])
    t0 = perf_counter()
    T, C = price(W)
    times["forms"] = perf_counter() - t0
    D = [
        (7, len(T[idx[2]][2]) + 7, idx, w, i)
        for i, ((_, idx), w) in enumerate(zip(C, W, strict=True))
    ]
    records = [p for p, idx in C]
    cases = {
        i: [T[j] for j in idx]
        for i, (p, idx) in enumerate(C)
        if p[2] <= 34 or p[0] == 44
    }
    t0 = perf_counter()
    with TemporaryDirectory() as d:
        exe = Path(d) / "peak"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O2",
                "-march=native",
                Path(__file__).with_name("_twoslots.cpp"),
                "-o",
                exe,
            ]
        )
        low = lower(exe, D, 3, list(range(len(W))))
    times["peak"] = perf_counter() - t0
    assert min(t[-1] for t in low) == low[51][-1] == 44
    return {"scores": records, "scripts": cases, "cost": low, "witness": witness}
