"""Allow the second feedback purchase to commit to two probes instead of one."""

from itertools import product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

import numpy as np

from ..fiftyseven.movement import read
from . import movement_rounds as fast
from ._write import emit

old = fast.old
p = old.p


def pressure(E, U, V, word=old.A):
    T = old.profile(E, word)
    k = 20 - len(word)

    def bad(a, skip):
        mask = 0
        for e in range(skip, k + 1):
            for j in range(6):
                mask |= T[j, k - e, e, p.C[a][j]]
        return int(mask)

    M = (1 << len(E)) - 1

    def repeat(i, j):
        deny = 0
        for r, (a, b) in enumerate(zip(p.C[i], p.C[j], strict=True)):
            if a != b:
                continue
            for e in range(k):
                deny |= T[r, k - e, e, 0] | T[r, k - e - 1, e, a]
        return int(deny)

    return {
        (i, j): M & ~(bad(i, 0) | bad(j, 1) | repeat(i, j)) for i, j in product(U, V)
    }


def clarify(path, E, word):
    possible = pressure(E, range(14), range(14), word)
    live = (1 << len(E)) - 1
    records = []
    print(
        "available",
        sorted([(m.bit_count(), k) for k, m in possible.items() if m], reverse=True)[
            :12
        ],
        flush=True,
    )
    total = 0
    for _ in range(18):
        if not live:
            break
        n, k = max(((m & live).bit_count(), k) for k, m in possible.items())
        if not n:
            break
        hit = possible.pop(k) & live
        ids = [j for j in range(len(E)) if hit >> j & 1]
        Y = p.expand(p.expand(E[ids]))
        v, t = fast.analyze(path, Y, word + k)
        total += len(v)
        success = (v.reshape(-1, 144) < t).all(1)
        keep = np.array(ids)[success]
        for j in keep:
            live ^= 1 << int(j)
        print(k, n, len(keep), live.bit_count(), flush=True)
        records.append([list(k), n, keep.tolist(), live.bit_count()])
        if total >= 3000000:
            break
    return {
        "cases": total,
        "opening": list(word),
        "cleared": records,
        "lost": [j for j in range(len(E)) if live >> j & 1],
    }


def run():
    prefix = read("movement_rounds", 64)["prefix"]
    stale = read("movement_gate", 64)["left"]
    numbers = [int(prefix[i], 16) for i in stale]
    H = old.unpack(np.array(numbers, dtype=np.uint64), 16)
    with TemporaryDirectory() as d:
        path = Path(d) / "round"
        check_output(
            ["g++", "-march=native", "-O2", "-std=c++17", "-x", "c++", "-", "-o", path],
            input=old.PACKER + old.FAST,
            text=True,
        )
        first = clarify(path, H, old.A)
        rows = []
        if first["lost"]:
            # Allow the intervening one-letter purchase before trying two together.
            remaining = H[first["lost"]]
            from .movement_gate import incoming

            unsafe = incoming(remaining, old.A)
            direct = [
                min(i for i, m in enumerate(unsafe) if not m >> x & 1)
                for x in range(len(remaining))
            ]
            for i in sorted(set(direct)):
                J = remaining[np.array(direct) == i]
                X = p.expand(J)
                v, m = fast.analyze(path, X, old.A + (i,))
                L = X[v >= m]
                if len(L):
                    fourth = clarify(path, L, old.A + (i,))
                    rows.append([i, len(J), len(L), fourth])
    return {"first": first, "four": rows}


if __name__ == "__main__":
    emit(run)
