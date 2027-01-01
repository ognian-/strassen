"""Shortest warning paths on the ten triples, retaining physical actions."""

from ..sixty.choicesbase import emit
from ..sixty.choicesdispatch import Verify, corners, past, route


def bound(h, base):
    e = 2 * max(0, (h - 14) // 2)
    if not e:
        return 58, base
    return 58 + e, 632 + 26 * (31 + e) - (8 if h % 2 else 22)


def loads(p, h):
    return [
        v + sum(x <= i < y <= i + h for x, y, _ in p["gaps"])
        for i, v in enumerate(p["immediate"])
    ]


def run():
    data = past(60, "choicesdispatch")
    S = Verify()
    X = corners[1]
    U = corners[1] & corners[2]
    fix = S.sums(U)
    splits = {}
    for i, (triple, neighbors, old) in data["graph"].items():
        W = frozenset(map(tuple, triple))
        D = S.sums(W)
        v = S.diagnostic(D, 1017, False)
        splits[i] = [triple, neighbors, v.bit_count()]
        assert v.bit_count() in (26, 29)
    assert sum(t[2] == 26 for t in splits.values()) == 2
    assert U <= X and fix.bit_count() == 30
    singles = [k for k, v in S.prices(fix)[1].items() if v == 3]
    assert len(singles) == 6
    support = [
        (k, [i for i, (D, M, V) in enumerate(S.terms) if D <= U and M >> k & 1])
        for k in singles
    ]
    aa, bb = data["paths"]
    low, bad = data["frontier"]
    best = aa[2][6][6]
    assert best[25] == 903
    rev = bb[2][0][6]
    control = route(S, rev, 1017)
    assert max(control["immediate"]) >= 29
    records = []
    for h in (*range(26), 36, 37, 115, 116):
        optimum = min(v + h * i for i, (v, k) in enumerate(low[1]))
        alt = min(v + h * i for i, (v, k) in enumerate(bad[1]))
        assert optimum < alt
        n, total = bound(h, optimum)
        e = n - 58
        w = best[:25] + [903] * e + best[25:]
        p = route(S, w, 1017)
        paid = loads(p, h)
        assert len(w) == n and sum(paid) == total and max(paid) == 26
        assert h < 16 or paid[14:-14] == [26] * 6 + (
            [24] * 4 if h % 2 else [24, 18, 24, 18, 24]
        ) + [26] * (21 + e - (1 - h % 2))
        ref = low[2][min(h, 25)][3]
        other = route(S, aa[2][ref][6], 1017)
        now = loads(other, h)
        assert sum(now) == optimum
        records.append(
            {
                "h": h,
                "length": n,
                "price": total,
                "penalty": total - optimum,
                "best_sum": [ref, optimum, max(now)],
                "other_order": alt,
                "loads": paid,
            }
        )
    # Pull the first neutral switch-side edit to the front of a 60-edit word.
    early = [903] + best[:25] + [903] * 2 + best[26:]
    fallback = route(S, early, 1017)
    moved = [loads(fallback, h) for h in (16, 17)]
    assert sum(moved[0]) >= records[16]["price"] and max(moved[1]) > 26
    return {
        "graph": splits,
        "common": support,
        "base": best,
        "orders": [rev, control["immediate"]],
        "records": records,
        "early": early,
        "changed": moved,
    }


if __name__ == "__main__":
    emit(run)
