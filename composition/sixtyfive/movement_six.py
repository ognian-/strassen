"""Tail options after the common wait in the six-change marked knot experiment."""

from itertools import combinations, pairwise, product
from math import comb

from ..sixtythree import movement_twentyone as base

p = base.p


def paths(word, n=16):
    rows = set()
    counts = []
    for j, (a, b) in enumerate(p.RIVALS):
        z = [p.C[d][j] for d in word]
        total = 0
        joints = 0
        for u, v, x, y in base.old.intervals(word, j):
            banned = set(range(u + 1, v)) | set(range(x + 1, y))
            if not all(
                z[i] != z[k] or k - i - 1 + len(banned) > 8
                for i, k in combinations(range(y, len(word)), 2)
            ):
                raise ValueError([j, u, v, x, y])
            remain = sorted(set(range(len(word))) - banned - {u, v, x, y})
            for extra in combinations(remain, 8 - len(banned)):
                deleted = banned | set(extra)
                keep = sorted(set(range(len(word))) - deleted)
                jumps = [(i, k) for i, k in pairwise(keep) if z[i] != z[k]]
                assert len(jumps) == 12
                joints += 1
                gap = sum(1 << i for i in deleted if i < n)
                for dates in product(
                    *(range(i + 1, min(k, n) + 1) for i, k in jumps if i < n)
                ):
                    moves = tuple((d, z[k]) for d, (_, k) in zip(dates, jumps) if d < n)
                    rows.add((a, b, z[keep[0]], gap, moves))
                    total += 1
        counts.append([j, joints, total])
    raw = 0
    for a, b, v, mask, moves in rows:
        L = mask.bit_count()
        t = len(moves)
        raw += sum(comb(L, i) for i in range(max(0, L - 4), 5)) * sum(
            comb(t, i) for i in range(max(0, t - 6), 7)
        )
    return sorted(rows), counts, raw


from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ._write import emit


def compiler(exe):
    pack = (
        base.PACKER.replace("i<10;", "i<12;")
        .replace(">5", ">6")
        .replace("30000000", "37000000")
    )
    fast = base.FAST
    for a, b in [
        ("21", "23"),
        ("H[4][6]", "H[4][7]"),
        ("all[6]", "all[7]"),
        ("int s=5", "int s=6"),
        ("s<5", "s<6"),
        ("T[6][5][5]", "T[6][7][7]"),
        ("forbid[5]", "forbid[7]"),
        ("][5-", "][6-"),
        ("int l=0;l<=e", "int l=max(0,e-4);l<=min(4,e)"),
    ]:
        assert a in fast
        fast = fast.replace(a, b)
    check_output(
        ["g++", "-march=native", "-O3", "-std=c++17", "-x", "c++", "-", "-o", exe],
        input=pack + fast,
        text=True,
    )


def reports(exe, step=1):
    rows, counts, raw = paths(base.A + base.LAST + (0, 1))
    values = [v for x in base.A for v in p.Q[x]]
    for a, b, z, gap, moves in rows:
        values.extend((a, b, z, gap))
        for d, c in moves:
            values.extend((d, c))
        values.extend((16, 1) * (12 - len(moves)))
    V = np.frombuffer(
        check_output([exe], input=" ".join(map(str, values)).encode()), dtype=np.uint64
    )
    exceptions, _ = base.old.illegal()
    V = V[::step]
    X = V[~np.isin(V & np.uint64((1 << 56) - 1), base.pack(exceptions))]
    print("counts", counts, raw, len(V), len(X), flush=True)
    return X, exceptions, [counts, raw, len(V), len(X)]


@cache
def menus(d):
    if d <= 5:
        return base.menus(d)
    m5 = base.menus(5)[0]

    def tail(w):
        if len(w) == d:
            yield w
            return
        for a in range(14):
            if all(x != y for b in w[-2:] for x, y in zip(p.C[a], p.C[b])):
                yield from tail(w + (a,))

    def cost(w):
        return sum(
            1 << (6 - abs(i - k))
            for i, k in combinations(range(len(w)), 2)
            for x, y in zip(p.C[w[i]], p.C[w[k]])
            if x == y
        )

    out = list(
        dict.fromkeys(
            [base.LAST + (0, 1)[: d - 5]] + [min(tail(w), key=cost) for w in m5]
        )
    )
    head = [v for u in p.C for v in u]
    for seq in out:
        row = base.events(seq)
        head.extend(seq)
        head.append(len(row))
        head.extend(v for record in row for v in record)
    return tuple(out), np.array(head, dtype=np.uint64).tobytes()


def study(exe, Y, word):
    d = 23 - len(word)
    menu, footer = menus(d)
    m = len(menu)
    head = np.array([d, m, *[v for x in word for v in p.Q[x]]], dtype=np.uint64)
    X = np.frombuffer(
        check_output([exe, "p"], input=head.tobytes() + footer + Y.tobytes()),
        dtype=np.uint16,
    )
    assert len(X) == len(Y) and X.max() <= m + 14
    hist = np.bincount(X, minlength=m + 15)
    print(
        "cut",
        word[14:],
        len(Y),
        len(menu),
        int(hist[0]),
        sum(hist[m:]),
        hist[m:].tolist(),
        flush=True,
    )
    return X, m


def guard(Y):
    H = p.prefix_states(Y, p.Q, 6, p.W)
    tests = []
    for j, (a, b) in enumerate(p.RIVALS):
        blocked = 0
        x, y = p.C[10][j], p.C[11][j]
        assert x != y
        for i, k, h in product(range(7), range(5), range(7)):
            l = 12 - i - k - h
            if not 0 <= l <= 4:
                continue
            for g, L in enumerate(H[a][i][k], 1):
                M = H[b][h][l]
                blocked |= L & M[x * g % 13 - 1]
                if k + l < 8:
                    blocked |= L & M[y * g % 13 - 1]
        tests.append(blocked.bit_count())
    assert not any(tests)
    return tests


def run():
    with TemporaryDirectory() as d:
        exe = Path(d) / "pack"
        compiler(exe)
        X, B, stats = reports(exe)
        gate = guard(B)
        print("guard", gate, flush=True)
        data = []
        for word in (base.A, base.B):
            if word == base.A:
                V = X
            else:
                V = base.pack(p.expand(p.expand(B)))
            hist = None
            missed = []
            for j in range(0, len(V), 2**20):
                v = V[j : j + 2**20]
                Y = base.unpack(v)
                marks, m = study(exe, Y, word)
                if word == base.A:
                    assert not (marks == 0).any()
                counts = np.bincount(marks, minlength=m + 15)
                hist = counts if hist is None else hist + counts
                missed.extend(hex(int(w)) for w in v[marks >= m])
            data.append(
                {
                    "failed": missed,
                    "fixed": [[j, int(n)] for j, n in enumerate(hist[:m]) if n],
                    "frequency": hist[m:].tolist(),
                }
            )
        return {"stats": stats, "exceptional": len(B), "guard": gate, "sides": data}


if __name__ == "__main__":
    emit(run)
