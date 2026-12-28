"""LVI. Two registers with arbitrary XOR recomputation, walk 19 axis zero."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..fiftyfive._peakcheck import replay
from ..fiftyfour.common import old, past
from ..fiftythree.lift import src

# Input sums read literal masks, which must be unit inputs or resident.
# Products have the list index and an immediate output mask. Sum gates
# consume both registers and forward to the indicated final outputs.
ORDER = [
    ("x", 0, 8, 64),
    ("p", 0, 7, 8),
    ("x", 0, 1, 2),
    ("x", 0, 3, 64),
    ("x", 0, 67, 128),
    ("p", 0, 9, 6),
    ("y", 0, 2, 16),
    ("y", 1, 18, 128),
    ("p", 1, 1, 48),
    ("y", 0, 18, 8),
    ("p", 0, 8, 128),
    ("x", 0, 1, 8),
    ("y", 1, 2, 4),
    ("p", 0, 0, 32),
    ("x", 0, 4, 32),
    ("y", 1, 16, 32),
    ("y", 1, 48, 128),
    ("y", 1, 176, 256),
    ("p", 0, 2, 32),
    ("y", 1, 432, 256),
    ("x", 0, 4, 16),
    ("x", 0, 20, 32),
    ("p", 1, 4, 34),
    ("x", 0, 52, 2),
    ("p", 1, 5, 1),
    ("y", 1, 16, 32),
    ("p", 0, 6, 2),
    ("x", 0, 4, 256),
    ("y", 1, 8, 64),
    ("y", 1, 72, 256),
    ("p", 0, 11, 1),
    ("x", 0, 32, 256),
    ("y", 1, 328, 256),
    ("p", 1, 12, 8),
    ("x", 0, 288, 16),
    ("x", 1, 304, 128),
    ("p", 1, 14, 192),
    ("y", 1, 8, 128),
    ("p", 1, 13, 0),
    ("x", 0, 304, 256),
    ("p", 0, 3, 18),
    ("s", 0, 0, 128),
    ("y", 1, 1, 64),
    ("y", 1, 65, 128),
    ("p", 1, 10, 0),
    ("s", 0, 0, 73),
]


def physical(W):
    inputs = inner = writes = 0
    used = []
    regs = [None, None]
    outputs = [0] * 8
    for op, dest, i, j in ORDER:

        def present(side, v):
            return v.bit_count() == 1 or (side, v) in regs

        if op in ("x", "y"):
            assert present(op, i) and present(op, j)
            inputs += 1
            regs[dest] = (op, i ^ j)
            continue
        if op == "p":
            x, y, _ = W[i]
            assert present("x", x) and present("y", y)
            used.append(i)
            f = 1 << i
        else:
            assert op == "s" and all(a == "p" for a, _ in regs)
            f = regs[0][1] ^ regs[1][1]
            inner += 1
        regs[dest] = ("p", f)
        for k in range(8):
            if j >> k & 1:
                outputs[k] ^= f
                writes += 1
    assert sorted(used) == list(range(15))
    assert outputs == [
        sum((z >> k & 1) << i for i, (_, _, z) in enumerate(W)) for k in range(8)
    ]
    assert inputs + inner + writes - 8 == 45
    return [inputs, inner, writes, outputs, ORDER]


def lower(exe, words, depth, keys):
    rows = [str(depth)]
    for i in keys:
        _, p, _f, w, _ = words[i]
        # Independent output lower price is supplied on stdin.
        rows.append(f"{i} {p}")
        rows.extend(" ".join(map(str, row)) for row in w)
    data = check_output([exe], input="\n".join(rows) + "\n", text=True)
    records = [list(map(int, l.split())) for l in data.splitlines()]
    assert [r[0] for r in records] == keys
    return records


def run(times, inputs):
    S = past(55, "sixpairs")
    goal = old("lift")["target"]
    W = [r[3] for r in S["words"]]
    for w in W:
        assert src.tensor(w) == goal
        assert any(min(x.bit_count(), y.bit_count()) > 1 for x, y, z in w)
    assert (
        replay(W, [(i, g, path) for i, _, _, g, path, _ in S["physical"]])
        == S["physical"]
    )
    counts = Counter()
    for _, _, q, _ in past(52, "split")["types"]:
        assert all(not x & 16 for x, _, _ in q)
        counts[sum(min(x.bit_count(), y.bit_count()) > 1 for x, y, z in q)] += 1
    assert min(counts) == 3
    live = physical(W[42])
    words = [
        (d, len(S["scripts"][f[2]][2]) + 7, f, w, k)
        for d, _, f, w, k in S["words"][:184]
    ]
    assert len(words) == 184
    t0 = perf_counter()
    with TemporaryDirectory() as d:
        exe = Path(d) / "slots"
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
        times["build"] = perf_counter() - t0
        first = lower(exe, words, 3, list(range(184)))
        audit = lower(exe, words, 4, [i for i, a, b, c in first if c < 45])
    times["search"] = perf_counter() - t0 - times["build"]
    strict = {i: z for i, *_, z in audit}
    assert min(strict.get(i, c) for i, a, b, c in first) == 45
    return {
        "first": first,
        "refined": audit,
        "old": sorted(counts.items()),
        "witness": live,
    }
