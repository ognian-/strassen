"""One late exchange authorized by an accepted receipt, or a quote at maturity."""

from collections import Counter
from itertools import combinations

from ..sixtyone.rightsets_cuts import geometry
from ..sixtyone.rightsets_escrow import checks, lock, rates, read
from ._write import emit


def cover(A, U, target):
    # All available future candidate sets. The last candidate needs no query.
    H = [[t for t, w in enumerate(A, 6) if (r ^ w).bit_count() <= 1] for r in range(32)]
    F = [set(L[:-1]) for L in H if L]
    assert all(not U & s for s in F)
    D = [h for h in range(6, 17) if h not in U]
    points = []
    for d in range(1, len(D) + 1):
        for P in combinations(D, d):
            policy = []
            for s in F:
                if 35 - target in s:
                    break
                h = next((v for v in P if v not in s), None)
                if h is None:
                    break
                policy.append(h)
            else:
                points.append([P, policy])
        if points:
            break
    return [len(H) - len(F), max(map(len, H)) - 1, len(points), *points[:1]]


def cuts():
    controls = read("rightsets_cuts", 61)
    assert controls["geometry"]["layers"] == geometry()["layers"]
    prices = Counter()
    rows = []
    for i, j, n, A, *_ in read("rightsets_service", 60)["execution"]["rows"]:
        a = cover(A, {i, j}, 17)
        b = cover(A, {i, j}, 18)
        assert a == b and len(a) == 4
        prices[a[1], len(a[3][0])] += 1
        rows.append([i, j, A, a])
    assert len(rows) == 110
    return {
        "counts": sorted(prices.items()),
        "records": rows,
        "old": controls["independent"]["counts"],
        "shared": controls["shared"]["bills"],
    }


def calendar(name, entry, changing):
    _, _, raw, tapes, ids = entry
    data = [(len(w), bytes.fromhex(v)) for w, v in raw]
    T = [checks(data, v, changing) for v in tapes]
    groups = Counter(ids)
    assert sum(groups.values()) == 144
    posted = 4 if changing else 1
    quotes = sorted({rates(k, changing)[0] for k in range(4)})
    clock = {rates(k, changing)[1]: rates(k, changing)[0] for k in range(4)}
    out = []
    for promise in (posted, None):
        face = set()
        L = []
        for seq in T:
            need = 0
            rows = []
            for d, (k, w, s, q, b, e, p) in enumerate(seq, 1):
                assert p in (0, clock[q])
                need = max(need, 4 + (promise or q) - b)
                if d >= 3:
                    face.add(need)
                    rows.append((need, e, p))
            L.append(rows)
        x0 = max(z[0][0] for z in L)
        best = []
        for x in sorted(face):
            if x < x0:
                continue
            choices = []
            for seq in L:
                S = [(d, e, p) for d, (t, e, p) in enumerate(seq, 3) if t <= x]

                def grant(g):
                    return max(0, g)

                choices.append(
                    [
                        min((grant(-e), d) for d, e, p in S),
                        min((grant(lock(e, p, x) - e), d) for d, e, p in S),
                        min(
                            (
                                grant(
                                    max(lock(e, v if p else 0, x) for v in quotes) - e
                                ),
                                d,
                            )
                            for d, e, p in S
                        ),
                    ]
                )
            cost = [max(v[mode][0] for v in choices) for mode in range(3)]
            if not best or any(
                c < min(r[1][k] for r in best) for k, c in enumerate(cost)
            ):
                best.append([x, cost, choices])
        split = []
        for i, S in enumerate(L):
            for d, (need, e, p) in enumerate(S, 3):
                if not p:
                    continue
                costs = [max(0, lock(e, h, max(x0, need)) - e) for h in quotes]
                if max(costs) > min(costs):
                    split.append([i, groups[i], d, max(x0, need), e, p, costs])
        out.append(
            {
                "promise": promise,
                "front": best,
                "splits": len(split),
                "first": split[:3],
            }
        )
    return {"name": name, "changing": changing, "quotes": quotes, "results": out}


def run():
    data = read("swapstreams")
    return {
        "cuts": cuts(),
        "prices": [
            calendar(v[0], v, b)
            for b in (False, True)
            for v in data
            if v[0] in ("burst", [[120, 1]])
        ],
    }


if __name__ == "__main__":
    emit(run)
