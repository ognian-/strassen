"""A pointwise compulsory action and the level sensor on successive six-drops."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import combinations, pairwise

import numpy as np

from ..sixtyfour import movement_strip as o
from ._write import emit

z = o.z
U = "011111111111011"


def one():
    pts = o.outputs(o.read("observations_digits", 61)["tails"])
    data = o.read("movement_strip", 64)
    full = o.read("movement_fifteen", 62)["cells"]
    cells = [(Q(full[i][0], 10000), Q(full[i][1], 10000)) for i in o.KEEP]
    l, h = Q(data["charts"][4][2]), Q(data["charts"][4][3])
    rights = o.m.allowed(o.expand(cells, Q(1, 10000)))
    cuts = sorted(
        {
            l,
            h,
            *(v for a, b, w, r in rights for v in (a, b) if l < v < h),
            *(
                v
                for u, (x, t, a, b) in z.library().items()
                if u[0] == "0" and len(u) <= 15
                for v in (a, b)
                if l < v < h
            ),
        }
    )
    trials = []
    for a, b in pairwise(cuts):
        q = (a + b) / 2
        if {v for left, right, v, _ in rights if left < q < right} != {U}:
            continue
        for y in [89, 598] + [
            y
            for y, g in pts.items()
            if len(set(g.values())) == 7 and y not in (89, 598)
        ]:
            row = pts[y]
            L = sorted(set(row.values()))
            sets = [o.offsets(U, q, q, v) for v in L]
            trials.append(
                [
                    str(a),
                    str(b),
                    y,
                    len(z.rivals(q, q, U)),
                    sum(bool(x & w) for x, w in combinations(sets, 2)),
                ]
            )
            if len(L) == 7 and all(sets) and not trials[-1][-1]:
                print("forced", trials[-1], L, [len(x) for x in sets], flush=True)
                return {
                    "point": str(q),
                    "trials": trials,
                    "bits": L,
                    "answers": [sorted(x) for x in sets],
                    "rows": sorted(row.items()),
                }
    print("none", trials[:12], flush=True)
    return {"trials": trials}


def records():
    tapes = o.read("observations_digits", 61)["tails"]

    def observe(v, i):
        w = tapes[i][0]
        return sum((1 << j) * p for j, p in enumerate(w) if (v >> j) & 1) % 1024

    def before(v):
        return ((1 + 8 * v) * 729 - 1) // 8 % 512

    assert len({before(v) for v in range(512)}) == 512
    C = {(v, i): (observe(v, i),) for i in range(8) for v in range(512)}
    archive = []
    for k in range(1, 10):
        R = defaultdict(set)
        S = defaultdict(set)
        for (v, i), word in C.items():
            R[word].add(v)
            S[tuple(sorted(word))].add(v)

        def bucket(c):
            n, row, values = max((len(t), w, sorted(t)) for w, t in c.items())
            return [n, row, values, sorted(Counter(map(len, c.values())).items())]

        archive.append([k, bucket(R), bucket(S)])
        C = {
            (v, i): w + (observe(v, i),)
            for (v, i), w in [
                ((pow(729, -1, 4096) * (1 + 8 * m) % 4096 // 8, j), word)
                for (m, j), word in C.items()
            ]
        }
    print("readings", [(k, a[0], b[0]) for k, a, b in archive], flush=True)
    return archive


def entries():
    data = o.read("movement_fifteen", 62)
    full = [(Q(a, 10000), Q(b, 10000)) for a, b in data["cells"]]
    cells = [full[i] for i in o.KEEP]
    req = o.read("movement_strip", 64)["menu"]
    roots = o.read("movement_entry", 58)["entrance"]["progressions"][-1][2]
    all_ = []
    for row in data["entries"]:
        w = row["entry"]
        n = len(w)
        P, _, k, r = z.old.evolve(w, roots[0][0], 39)[1][-1]
        assert all(
            (v[0], v[2] % 32768, v[3]) == (P, k % 32768, r)
            for rt in roots
            for v in [z.old.evolve(w, rt[0], 39)[1][-1]]
        )
        x = Q(P, 1 << n)
        D = np.arange(r, 32768, 1 << (39 - n))
        costs = []
        for j in range(1, 16):
            live = np.zeros_like(D, dtype=np.int16)
            labels = []
            for u, (a, t, l, h) in z.library().items():
                if len(u) != j or u[0] != "0" or not l < x < h:
                    continue
                W = z.weights(j)[(pow(3, k, 1 << j) * a + D) % (1 << j)]
                live += W >= t
                if u.count("1") - t == 6:
                    labels.append((u, W, t))
            for u, W, t in labels:
                usable = np.unique(D[(live == 1) & (W == t)] % (1 << j))
                if not len(usable):
                    continue
                q = Q(z.old.update(P, n, u), 1 << (n + j))
                dest = [i for i, (l, h) in enumerate(cells) if l < q < h]
                costs.append(
                    [j, u, len(usable), int(usable[0]), str(q), dest, u in req]
                )
            D = D[live == 0]
        all_.append([n, costs, len(D), row["free"][0]])
    print("both entries", all_, flush=True)
    return all_


def run():
    return {"witness": one(), "histories": records(), "entries": entries()}


if __name__ == "__main__":
    emit(run)
