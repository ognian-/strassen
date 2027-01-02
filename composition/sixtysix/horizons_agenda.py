"""One physical raw choice for two possible seed denials."""

from itertools import product

from ..fiftynine.addressjets import old
from ..sixtyfive.horizons_agenda import R
from ._write import emit


def run():
    pur = R.pur
    data = pur.past(54, "priorityclauses")
    E, _ = pur.letters(
        "recent", data, [pur.expand(q, len(data["marks"])) for q in data["parts"]]
    )
    raw, sig, _, arrive = pur.alphabets()
    K = list(E)
    past = old(65, "horizons_agenda")
    src = past["sources"]
    origins = past["origins"]
    T = [(1, 2), (1, 4), (1, 10)]
    outputs = []
    for F, w in [(R.BASE, 559), ((451, 487, 563, 577, 703, 775), 558)]:
        U = pur.union(K[i] for i in F)
        P = pur.private(tuple(K[i] for i in F))

        def one(seed, U=U, P=P, w=w):
            M = [
                (j, a, t)
                for j, x in enumerate(K)
                for a, t, b in E[x]
                if b == seed and (1, t) in T and (b, t) in arrive
            ]
            rows = {s: [] for s in src}
            near = {
                (s, i): len(pur.swaps(raw[s], raw[i]))
                for s, i in product(src, range(len(raw)))
            }
            for j, a, t in M:
                for i, x in enumerate(sig):
                    if x == a:
                        for s in src:
                            if near[s, i] <= 3:
                                rows[s].append((j, i, t))
            X = {
                s: {K[j] & ~U: (j, i, t) for j, i, t in L if K[j] & ~U}
                for s, L in rows.items()
            }
            pool = sorted(set.intersection(*(set(M) for M in X.values())))
            neutral = [
                next((v for v in rows[s] if not K[v[0]] & (~U | P[2])), None)
                for s in src
            ]
            first = []
            for g, s in origins:
                can = {}
                for j, i, t in rows[s]:
                    if not (P[g] if g != 2 else P[g] & K[w]) & ~K[j]:
                        continue
                    a = K[j] & ~U
                    if a not in pool:
                        continue
                    tri = next(
                        (
                            [X[s][y], X[s][z]]
                            for y in pool
                            if a & ~y and y & ~a
                            for z in pool
                            if z & ~(a | y)
                        ),
                        None,
                    )
                    if tri:
                        can.setdefault(i, [(j, i, t), *tri])
                first.append(can)
            return neutral, first, [[X[s][x] for x in pool] for s in src]

        A, B = one(1), one(9)
        choice = []
        for (g, s), D, H in zip(origins, A[1], B[1], strict=True):
            same = next(iter(D.keys() & H.keys()), None)
            best = (
                (0, len(pur.swaps(raw[s], raw[same])), same, D[same], H[same])
                if same is not None
                else min(
                    (
                        (
                            max(
                                len(pur.swaps(raw[i], raw[z])),
                                len(pur.swaps(raw[j], raw[z])),
                            ),
                            len(pur.swaps(raw[s], raw[z])),
                            z,
                            D[i],
                            H[j],
                        )
                        for i, j, z in product(D, H, range(len(raw)))
                        if len(pur.swaps(raw[s], raw[z])) <= 3
                    ),
                    default=None,
                )
            )
            choice.append([g, s, best])
        print(
            [x[-1] and x[-1][:3] for x in choice],
            [sum(bool(z) for z in M[0]) for M in (A, B)],
            flush=True,
        )
        outputs.append([choice, [[M[0], M[2]] for M in (A, B)]])
    return outputs


if __name__ == "__main__":
    emit(run)
