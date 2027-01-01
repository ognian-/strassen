"""Sharp announced inspector under the push-on-creation clock."""

from collections import Counter
from itertools import combinations, pairwise
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyeight.rightsets_rank import stock
from ..fiftyseven.rightsets import read
from ..fiftyseven.rightsets_rank import ORDER
from ..sixty.rightsets_rank import price
from .rightsets_common import emit


def exposure(t):
    assert t[:7] == [14, 0, 8, 0, 3, 201, 1]
    # The first wrong contribution occurred at time zero. Grant the
    # surviving row its next push as early as its actual creation.
    when = 1
    birth = 1
    for i in range(7, len(t), 7):
        j, r, _a, c, s, d, u = t[i : i + 7]
        if r & 8:
            return birth
        when += 2 + int(j in (7, 10)) + u
        if c & 8:
            return when
        assert s & 1 and d & 8
        if s == 3:
            birth = when
    raise AssertionError(t)


def local():
    with TemporaryDirectory() as d:
        path = Path(d) / "rows"
        check_output(
            [
                "c++",
                "-std=c++20",
                "-O2",
                Path(__file__).with_name("rightsets_live.cpp"),
                "-o",
                path,
            ]
        )
        text = check_output([path], text=True)
    records = []
    for l in text.splitlines():
        t = list(map(int, l.split()))
        if l[0] != " ":
            records.append([t, []])
        else:
            assert exposure(t) >= 8
            records[-1][1].append([exposure(t), t])
    return records


def guard(W, T):
    reg = [None, None]
    live = [0] * 15
    flags = []
    used = set()
    cost = 0
    for j, (op, k, u, v) in enumerate(T):
        if op in ("x", "y"):
            assert all(t.bit_count() == 1 or (op, t) in reg for t in (u, v))
            reg[k] = (op, u ^ v)
            cost += 1
        else:
            if op == "p":
                assert u not in used
                used.add(u)
                assert all(
                    t.bit_count() == 1 or (a, t) in reg
                    for a, t in zip(("x", "y"), W[u][:2], strict=True)
                )
                form = 1 << u
            else:
                assert op == "s" and reg[0][0] == reg[1][0] == "p"
                form = reg[0][1] ^ reg[1][1]
                cost += 1
            cost += v.bit_count()
            reg[k] = ("p", form)
            for i in range(15):
                if form >> i & 1:
                    live[i] ^= v
        for i, v in enumerate(live):
            if w := v & ~W[i][2]:
                flags.append([j, i, w])
    assert len(used) == 15 and live == [z for x, y, z in W]
    assert cost - 8 == 44
    h = flags[0][0]
    assert flags == [[j, 14, 8] for j in range(h, h + 8)]
    return h


def alternate():
    # 7 no longer shares 18 with 1. Instead 1 leaves 144 for 2.
    seven = [("y", 0, 16, 2), ("y", 0, 18, 8), ("p", 0, 7, 128)]
    new = [
        ("y", 1, 128, 16),
        ("y", 0, 144, 2),
        ("p", 0, 1, 48),
        ("x", 0, 4, 32),
        ("y", 1, 144, 32),
        ("y", 1, 176, 256),
        ("p", 1, 2, 32),
    ]
    base = [ORDER[j:k] for j, k in pairwise([0, 3, 8, 10, 15, 18, 30, 46])]
    short = [*base[0], *base[4], *seven]
    long = [*base[2], *base[3], *new, *ORDER[23:30]]
    assert len(short) == 9 and len(long) == 21
    return [[*A, *base[6], *B] for A, B in ((short, long), (long, short))]


def panels(offsets):
    intervals = [sum(1 << j for j in range(h, h + 8)) for h in sorted(offsets)]
    # Exactly four dates need one from each disjoint window.
    pay = []
    for dates in combinations(range(7, 45), 4):
        z = sum(1 << a for a in dates)
        if all(z & t for t in intervals):
            pay.append(dates)
    return pay


def run():
    old = read("rightsets_rank", 60)["payment"]
    repeat = price()
    assert repeat["control"] == old["control"] == [45, 41, 44]
    W = [V for r, V in stock() if r == 7][26]
    assert [z for x, y, z in W] == [
        32,
        48,
        32,
        219,
        34,
        2,
        8,
        128,
        1,
        6,
        73,
        1,
        8,
        201,
        193,
    ]
    A = []
    for m in range(64):
        order = (
            [i for i in range(6) if m >> i & 1]
            + [6]
            + [i for i in range(6) if not m >> i & 1]
        )
        A.append(guard(W, [t for i in order for t in old["blocks"][i]]))
    scripts = alternate()
    B = [guard(W, T) for T in scripts]
    assert B == [16, 28]
    V = set(A + B)
    checks = panels(V)
    assert (14, 22, 30, 38) in checks
    R = local()
    return {
        "control": repeat["control"],
        "before": sorted(set(A)),
        "new": scripts,
        "starts": sorted(V),
        "four": checks,
        "old_four": len(panels(set(A))),
        "overlap": R,
        "exposure": sorted(Counter(j for _, S in R for j, t in S).items()),
    }


if __name__ == "__main__":
    emit(run)
