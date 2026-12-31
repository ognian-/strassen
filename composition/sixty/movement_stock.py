"""Distinct rooted triples, one error in all, no address 1423."""

import argparse
import json
from collections import Counter
from pathlib import Path

from ..fiftyseven import movement_tips as t

LIX = {
    460,
    487,
    662,
    756,
    769,
    812,
    924,
    1046,
    1056,
    1061,
    1182,
    1341,
    1353,
    1418,
    1423,
    1424,
    1425,
    1584,
    1633,
}
HARD = 4294983684
OMIT = {
    1423: (set(t.STOCK), {296, 1423}, {310, 1131}),
    460: (LIX, {460}, {506}),
    487: (LIX, {487}, {320}),
    1061: (set(t.STOCK), {629, 1061}, {1075, 1240}),
}


def mask(values):
    return sum(1 << j for j in values)


def encode(V, keys):
    """Project to the used addresses, preserving every candidate and mistake budget."""
    return [[a, sum((s >> j & 1) << i for i, j in enumerate(keys)), e] for a, s, e in V]


def check_hard(V, arcs):
    # Both original policies. The second gets its label from its occupied terminal.
    paid = t.read("coded", 59)["feedback"]
    assert paid["distinct"][0] == 2273 and paid["reuse"][0] == 1428
    first = paid["distinct"][2]
    path = (
        None,
        1341,
        1425,
        1425,
        296,
        224,
        1046,
        294,
        1061,
        310,
        -1,
        296,
        212,
        1424,
        -1,
        1061,
        -1,
        1065,
        -1,
        -1,
        0,
        0,
        -1,
        576,
        -1,
        239,
        1418,
        -1,
        0,
        0,
        296,
        1423,
    )

    def plant(i, R):
        if i >= 32 or path[i] < 0:
            s = {a for a, _, _ in R}
            assert len(s) <= 1
            return next(iter(s), -1)
        j = path[i]
        return [
            j,
            *[
                plant(
                    2 * i + v,
                    [
                        (a, b, e - int(b >> j & 1 != v))
                        for a, b, e in R
                        if e or b >> j & 1 == v
                    ],
                )
                for v in [0, 1]
            ],
        ]

    second = plant(1, V)
    rows = t.read("batchtriples", 56)["batch"]["rows"]
    retained = []
    for T in (first, second):
        keys, hist = t.bt.replay(V, T)
        charges = []

        def price(tree, a, s, e, used, charges=charges):
            if isinstance(tree, int):
                assert a == tree
                crew = used | {1341, 1425}
                b = mask(crew)
                left = sum(
                    w * max(0, d - (b & int(m, 16)).bit_count()) for w, d, m in rows
                )
                charges.append(3573 - 2304 * (18 - len(crew)) + left)
                return
            j, l, r = tree
            k = (s >> j) & 1
            price((l, r)[k], a, s, e, used | {j})
            if e:
                price((r, l)[k], a, s, 0, used | {j})

        for a, b, e in V:
            price(T, a, b, e, set())
        assert max(charges) == 2273
        retained.append([keys, hist, max(charges)])
    # LIX fractional mixture. The 325-weight hard replies can use overlapping addresses.
    fixed = {1046, 1341, 1418, 1423, 1424, 1425}
    weights = dict.fromkeys(fixed, 325)
    weights.update(
        {
            460: 133,
            487: 145,
            488: 17,
            494: 15,
            495: 15,
            496: 15,
            498: 15,
            499: 40,
            576: 75,
            662: 95,
            666: 50,
            756: 245,
            769: 325,
            777: 65,
            806: 13,
            812: 260,
            875: 13,
            894: 80,
            924: 234,
            1056: 325,
            1061: 325,
            1071: 39,
            1182: 217,
            1209: 30,
            1223: 125,
            1242: 91,
            1251: 70,
            1353: 312,
            1584: 55,
            1609: 125,
            1633: 299,
        }
    )
    assert sum(weights.values()) == 5813
    assert (
        min(
            sum(w for j, w in weights.items() if m >> j & 1) - 325 * d
            for m, d in arcs.items()
        )
        == 0
    )
    mix = (
        (234, {756, 924, 1056, 1353}),
        (65, {460, 769, 777, 1182, 1223, 1353, 1633}),
        (13, {769, 875, 1071, 1223, 1353, 1633}),
        (13, {666, 806, 894, 1056, 1071}),
    )
    budget = weights.copy()
    for w, extra in mix:
        menu = sorted(fixed | extra | {1061})
        T, _ = t.bt.adaptive(V, menu, 5)
        assert T is not None and t.bt.replay(V, T)[1][-1][0] <= 5
        for j in menu:
            budget[j] -= w
    assert min(budget.values()) >= 0
    return {
        "first_second": retained,
        "total_325ths": sum(weights.values()),
        "mixture": [w for w, _ in mix],
    }


def run(T, raw, arcs, data):
    assert (len(T), len(raw), sum(map(len, raw.values())), len(arcs), len(data)) == (
        1669,
        492,
        4214,
        26395,
        650,
    )
    assert arcs[mask({1341, 1425})] == 2
    checks = check_hard(data[HARD], arcs)
    S = {
        "LVII": set(t.STOCK),
        "LIX": LIX,
        "failed": (LIX - {812, 1182, 1584}) | {777, 806, 1223},
    }
    for j, (A, D, E) in OMIT.items():
        S[str(j)] = (A - D) | E
        assert j not in S[str(j)]
    reports = {}
    programs = []
    keys = sorted(S["1423"])
    for name, s in S.items():
        assert len(s) == 19
        t.bt.verify(s, arcs)
        fail = []
        depth = Counter()
        lengths = Counter()
        hard = None
        for ticket, V in sorted(data.items()):
            q, _ = t.bt.adaptive(V, sorted(s), 5)
            if q is None:
                fail.append(ticket)
                continue
            used, h = t.bt.replay(V, q)
            assert set(used) <= s and h[-1][0] <= 5
            depth[h[-1][0]] += 1
            lengths.update(dict(h))
            if ticket == HARD:
                hard = q
            if name == "1423":
                programs.append([ticket, q])
        assert fail == ([36, 2147483684] if name == "failed" else [])
        reports[name] = {
            "stock": sorted(s),
            "fail": fail,
            "max_depths": sorted(depth.items()),
            "all": sorted(lengths.items()),
            "hard": hard,
        }
    # Witness table for a quick independent replay. Preserve all roots including
    # their full initial answers and the residual projected word set.
    roots = [
        [a, q, sorted({b for _, b, _ in encode([(a, s, 1) for s in rows], keys)})]
        for (a, q), rows in sorted(raw.items())
    ]
    return {
        "hard": checks,
        "stock": reports,
        "common": sorted(set.intersection(*(s for k, s in S.items() if k != "failed"))),
        "positions": [[j, *[x.bit_length() - 1 for x in T[j]]] for j in keys],
        "roots": roots,
        "trees": programs,
    }


def dump(result, out):
    Path(out).write_text(
        json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n"
    )


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True)
    T, raw, arcs, ids = t.tables()
    dump(run(T, raw, arcs, {r: t.bt.options(r, raw) for r in ids}), p.parse_args().out)
