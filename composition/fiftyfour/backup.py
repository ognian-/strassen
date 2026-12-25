"""Independent recovery of a lost reading. Calendar feasibility of the backups."""

from itertools import combinations
from math import factorial
from pathlib import Path
from subprocess import check_output
from subprocess import run as compile_cpp
from tempfile import TemporaryDirectory
from time import perf_counter

import numpy as np

from . import _addresses as ad

# Explicit grouped orders for the cases where a scalar minimum might need
# two more checkpoints. Rotation and reversal preserve the available windows.
SCHEDULES = {
    5: [
        ([230, 428], [0, 4, 9, 1, 6, 2, 5, 7, 3, 8]),
        ([372, 241, 155], [0, 7, 4, 5, 6, 2, 8, 9, 1, 3]),
    ],
    6: [
        ([187, 380, 1372], [0, 1, 7, 9, 11, 10, 2, 6, 8, 3, 4, 5]),
        ([918, 1637, 1734], [0, 5, 3, 11, 4, 8, 1, 7, 2, 9, 6, 10]),
    ],
    7: [
        ([1989, 6947], [0, 8, 9, 1, 5, 11, 12, 3, 4, 13, 2, 6, 7, 10]),
        ([2958, 5241, 1658], [0, 12, 13, 2, 7, 8, 11, 1, 9, 3, 4, 5, 6, 10]),
    ],
}


def obstruction(C, r):
    """Cover every lost direction at least once by an odd coefficient."""
    W = abs(C) % 2
    W = W[:, np.argsort(W.sum(axis=0), kind="stable")]
    covers = [sum(1 << int(i) for i in np.flatnonzero(z)) for z in W]
    support = [sum(1 << int(i) for i in np.flatnonzero(z)) for z in W.T]
    counts = [0] * (r + 1)

    def visit(missing, options, k):
        counts[k] += 1
        if not missing:
            return True
        if not k:
            return False
        j = (missing & -missing).bit_length() - 1
        opts = options & support[j]
        if k == 1:
            # One remaining measurement must meet all open obligations.
            while opts and missing:
                b = missing & -missing
                opts &= support[b.bit_length() - 1]
                missing ^= b
            return bool(opts)
        while opts:
            u = opts & -opts
            opts ^= u
            options ^= u
            if visit(missing & ~covers[u.bit_length() - 1], options, k - 1):
                return True
        return False

    assert not visit((1 << len(support)) - 1, (1 << len(covers)) - 1, r)
    return counts[1:]


def swaps(source, end):
    L = list(source)
    word = []
    for j, u in enumerate(end):
        for i in range(L.index(u) - 1, j - 1, -1):
            L[i], L[i + 1] = L[i + 1], L[i]
            word.append(format(i, "x"))
    assert L == end
    return "".join(word)


def cyclic(package, base):
    rows, order = package

    def signature(v):
        return tuple(q >> v & 1 for q in rows)

    S = {}
    for i in base:
        S.setdefault(signature(i), []).append(i)
    for j in range(len(order)):
        T = order[j:] + order[:j]
        for x in (T, T[::-1]):
            # Equal signatures give identical positions for every requested
            # window. Keep their previous relative order.
            pools = {k: iter(v) for k, v in S.items()}
            t = [next(pools[signature(u)]) for u in x]
            yield swaps(base, t), t


def double(p, L):
    groups = SCHEDULES[p]
    return min(
        (len(v) + len(w), [v, w], [a[0], b[0]])
        for a, b in (groups, groups[::-1])
        for v, t in cyclic(a, L)
        for w, _ in cyclic(b, t)
    )


def single(work, p, L, R):
    payload = [f"{p} {R.shape[1]}"]
    # Column permutation is immaterial and puts the rarest constraints first.
    M = R[:, np.argsort((R % 2).sum(axis=0), kind="stable")]
    for m in ad.panel(p)[2]:
        key = sum(1 << j for i, j in enumerate(L) if m >> i & 1)
        payload.append(str(m) + " " + " ".join(map(str, M[key])))
    lines = check_output(
        [work], input="\n".join(payload) + "\n", text=True
    ).splitlines()
    n, b, g, u = map(int, lines[0].split())
    assert n == factorial(2 * p - 1) // 2 and n >= b >= g
    best = {}
    last = None
    for line in lines[1:]:
        r, fee, book = line.split()
        if fee == last:
            continue
        last = fee
        T = [L[int(i, 16)] for i in book]
        word = swaps(L, T)
        assert len(word) == int(fee)
        Z = ad.observe(T)
        k = int(r)
        q = next(c for c in combinations(Z, k) if sufficient(R, c))
        best[k] = [int(fee), [word], [list(q)]]
    return {"cycles": n, "binary": b, "integral": g, "unit": u, "choices": best}


def sufficient(R, A):
    return bool(np.all(np.gcd.reduce(abs(R[list(A)]), axis=0) == 1))


def prove(p, R, L, plan):
    price, w, groups = plan
    assert sum(map(len, w)) == price
    V = []
    full = (1 << (2 * p)) - 1
    for moves, asks in zip(w, groups, strict=True):
        L = ad.permute(L, moves)
        assert sorted(L) == list(range(2 * p))
        roots = ad.observe(L)
        assert all(m in roots or m ^ full in roots for m in asks)
        V.extend(asks)
        ad.physical(p, [L])
    assert sufficient(R, V)
    return int(np.count_nonzero((abs(R[V]) == 1).sum(axis=0) == 0))


def run(times, inputs):
    result = []
    with TemporaryDirectory() as tmp:
        work = str(Path(tmp) / "backup")
        compile_cpp(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                work,
            ],
            check=True,
        )
        for p, k in [(3, 2), (4, 3), (5, 5), (6, 6), (7, 5)]:
            O, W = ad.route(p, ad.menu(p, "open"))
            R, _ = ad.inverse(p, W)
            U = ad.panel(p)[2]
            nodes = obstruction(R[U[: len(U) // 2]], k - 1)
            t = perf_counter()
            A = single(work, p, O[-1], R)
            times[str(p)] = perf_counter() - t
            for pick in A["choices"].values():
                prove(p, R, O[-1], pick)
            if k in A["choices"]:
                plan = A["choices"][k]
            else:
                plan = double(p, O[-1])
            n = prove(p, R, O[-1], plan)
            assert sum(map(len, plan[2])) == k
            result.append(
                {
                    "p": p,
                    "extra": k,
                    "exclude": nodes,
                    "one": A,
                    "plan": plan,
                    "needs_gcd": n,
                }
            )
    return result
