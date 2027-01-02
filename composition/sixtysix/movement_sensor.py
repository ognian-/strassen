"""One internal signed calibration jump and actual consecutive six-drops."""

from collections import Counter, defaultdict
from fractions import Fraction as Q
from functools import cache
from itertools import combinations, pairwise

from ..sixtyfour import movement_strip as o
from ._write import emit


def run():
    archive = o.read("movement_strip", 64)
    tapes = o.read("observations_digits", 61)["tails"]
    V = [
        [
            sum((1 << j) * p for j, p in enumerate(w[0]) if i >> j & 1) % 1024
            for i in range(512)
        ]
        for w in tapes
    ]
    actual = []
    data = o.read("movement_fifteen", 62)
    for i, rec in enumerate(archive["samples"]):
        start = data["entries"][i]["entry"]
        k = o.z.old.evolve(start, rec["K"], 39)[1][-1][2]
        seq = []
        for n, (w, c, b) in enumerate(rec["trail"]):
            t = pow(3, k - 6 * n, 1 << 15)
            assert t % 8 == 1
            q = (b + t * o.z.library()[w][0]) % (1 << len(w))
            assert o.z.old.code(q, len(w)) == c
            seq.append([t // 8 % 512, t // 4096, w, b])
        assert all((729 * r[0] + 91) % 512 == l[0] for l, r in pairwise(seq))
        actual.append(seq)
    q = Q(o.read("movement_seven", 65)["witness"]["point"])

    @cache
    def legal(v):
        return o.offsets("011111111111011", q, q, v)

    results = []
    for n in range(1, 7):
        states = []
        for domain in [False, True]:
            if domain:
                indices = {x[0] for s in actual for x in s[n - 1 :]}
            else:
                indices = set(range(512))
            groups = [defaultdict(set), defaultdict(set)]
            for v in indices:
                W = [v]
                for _ in range(n - 1):
                    W.append((729 * W[-1] + 91) % 512)
                obs = [tuple(row[x] for x in reversed(W)) for row in V]
                tape = set(obs)
                for k in range(1, n):
                    for x in {u[:k] for u in obs}:
                        for y in {u[k:] for u in obs}:
                            tape.add(x + y)
                for y in tape:
                    groups[0][y].add(v)
                    groups[1][tuple(sorted(y))].add(v)
            for sorted_, G in enumerate(groups):
                cap = max(map(len, G.values()))
                worst = None
                if cap > 1:
                    for h, T in sorted(G.items()):
                        if len(T) == cap and all(
                            not legal(l) & legal(r) for l, r in combinations(T, 2)
                        ):
                            worst = [list(h), sorted(T)]
                            break
                hist = sorted(Counter(map(len, G.values())).items())
                states.append([domain, sorted_, len(indices), hist, worst])
                print(n, domain, sorted_, hist, worst, flush=True)
        results.append([n, states])
    return {"actual": actual, "checks": results}


if __name__ == "__main__":
    emit(run)
