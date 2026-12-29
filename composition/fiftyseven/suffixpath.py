"""Return the contracted balanced path to the concealed pair and triple lists."""

from collections import defaultdict
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftyfour._clauses import pack_words, unpack_words
from ..fiftysix.threebanks import worlds
from ..fortyseven.common import get
from .shelltwo import checkout

REQUIRES = ("fourbanks",)


def arrangement(T, fixed, b, d):
    U = sorted(
        {tuple(sorted(x for x in t if fixed[x] == b)) for t in T},
        key=lambda p: (-len(p), p),
    )
    s = defaultdict(int)
    for t in U:
        for x in t:
            s[x] += len(t)
    initial = set(U[0])
    order = list(U[0]) + [
        x for x in sorted(s, key=lambda x: (-s[x], x)) if x not in initial
    ]
    assert len(initial) == d
    rev = {x: i for i, x in enumerate(order)}
    return order, [tuple(rev[x] for x in t) for t in U if len(t) >= 2]


def edges(d):
    k = d + 1
    return [(u, u + w) for w in range(1, k, 2) for u in range(int(w == 1), k - w + 1)]


def solve(exe, T, C, b, d, seed):
    order, lists = arrangement(T, C, b, d)
    rows = [[d, len(order), len(lists)], *[[len(t), *t] for t in lists]]
    text = "\n".join(" ".join(map(str, row)) for row in rows) + "\n"
    out = check_output([exe, str(seed), "1"], input=text, text=True).splitlines()
    assert len(out) == 2 and out[1].startswith("w ")
    E = edges(d)
    return {x: E[int(v)] for x, v in zip(order, out[1].split()[1:], strict=True)}


def descend(k, e):
    return tuple((k if a == 1 else a) for a in e)


def prove(k, D):
    # One discarded edge. Check the actual reading after merging the rows
    # 1 and k on the input side, including cancellation in the columns.
    A = ((0, 1), *D)
    assert len(A) == len(set(A))
    lost = 0
    peak = 0
    odd = sum(1 << x for x in range(1, k, 2))
    chords = [(x, y) for x, y in D if y > x + 1]
    for i, (left, r) in enumerate(D):
        if r == left + 1 and not any(x <= left < y for x, y in chords):
            h = odd ^ ((1 << r) - 1)
            if h.bit_count() > k // 2:
                h ^= (1 << (k + 1)) - 1
        else:
            h = checkout(k, A, i + 1)
        assert h >> k == (h >> 1 & 1)
        merged = h & ~2
        off = (merged & 1) + (merged >> k)
        for t, e in enumerate(D):
            a, b = descend(k, e)
            z = ((merged >> a) & 1) + ((merged >> b) & 1) - off
            assert abs(z) == int(i == t)
        short = merged.bit_count()
        assert k // 2 - 1 <= short <= k // 2
        peak = max(peak, k - short)
        lost += short * (short < k // 2)
    return peak, lost


def verify(d, A, T):
    k = d + 1
    # For paths without a chord the full path certifies every one
    # of their sublists. Keep maximal sets in the remaining cases.
    X = set()
    for t in T:
        D = [A[a] for a in t if a in A]
        assert len(D) == len(set(D)) <= d
        X.add(frozenset(D))
    full = frozenset((i, i + 1) for i in range(1, k))
    assert full in X
    seen = []
    peak = 0
    losses = 0
    requests = 0
    for w in sorted(X, key=lambda a: (-len(a), tuple(sorted(a)))):
        if any(w <= p for p in seen):
            continue
        seen.append(w)
        a, b = prove(k, tuple(sorted(w)))
        peak = max(peak, a)
        losses += b
        requests += len(w)
    assert peak == k // 2 + 1
    return {
        "columns": len(A),
        "chords": sum(v - u != 1 for u, v in A.values()),
        "distinct": len(X),
        "maximal": len(seen),
        "certified": requests,
        "peak": peak,
        "peak_losses": losses,
    }


def build(folder):
    exe = Path(folder) / "construction"
    check_call(
        [
            "g++",
            "-std=c++20",
            "-O3",
            Path(__file__).with_name("_suffixpath.cpp"),
            "-o",
            exe,
        ]
    )
    return exe


def report(exe, reader, F, seeds):
    T = sorted(set(F), key=lambda a: (-len(a), a))
    d = reader["symbols"] // 4
    C = {
        (v & 32767): (v >> 15 & 2047) // (d + 1) for v in unpack_words(reader["map"], 5)
    }
    D = {}
    parts = []
    for b, seed in enumerate(seeds):
        A = solve(exe, T, C, b, d, seed)
        parts.append(verify(d, A, T))
        for x, (a, v) in A.items():
            assert x not in D
            D[x] = x + (b << 15) + (a << 17) + (v << 26)
    assert len(D) == len(C)
    return {
        "m": reader["length"],
        "d": d,
        "seeds": seeds,
        "parts": parts,
        "peak": (d + 1) // 2 + 1,
        "losses": sum(map(len, F)) * reader["rows"],
        "map": pack_words([D[x] for x in sorted(D)], 5),
    }


def run(times, inputs):
    readers = get("fourbanks", inputs)
    F = worlds()
    with TemporaryDirectory() as h:
        exe = build(h)
        return [
            report(exe, readers[1], F[2], (0, 0, 0, 0)),
            report(exe, readers[2], F[3], (0, 3, 0, 32)),
        ]
