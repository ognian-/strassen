"""Four proof clients. Every query is a paid cut in the observed names."""

import argparse
import json
from collections import Counter
from itertools import combinations, permutations
from pathlib import Path

from .clients import BASE

ORDERS = [(0, 1, 5, 3, 2), (0, 2, 3, 5, 4)]
ALL = list(combinations(range(8), 2))


def menus(data):
    raw = Counter({int(k): v[0] for k, v in data["columns"].items()})
    unrestricted = raw.copy()
    unrestricted.update(data["special"].values())
    for name, pool, w in [
        ("all", unrestricted, 0),
        ("old", unrestricted, 21),
        ("internal", raw, 21),
        ("extended", unrestricted, 85),
        ("inside", raw, 85),
    ]:
        yield name, {m: n for m, n in pool.items() if not w or m & w}


def separates(m, a, b):
    return (m >> a ^ m >> b) & 1


def score(order, m):
    return sum(
        separates(m, i, j) for i, j in zip(order, order[1:] + order[:1], strict=True)
    )


def compare(M):
    def crossings(C):
        return [
            sorted(m for m in M if score(C[:i] + (6,) + C[i:], m) > 2)
            for i in range(len(C))
        ]

    def good(k):
        for x in combinations(range(8), k):
            for P in permutations(x[1:]):
                C = x[:1] + P
                if P[0] < P[-1] and all(score(C, m) <= 2 for m in M):
                    yield C

    assert all(score(C, m) <= 2 for C in ORDERS for m in M)
    assert not list(good(6))
    # A longer cyclic interval order restricts to a six-order.
    return {"gaps": [crossings(C) for C in ORDERS], "pentagons": list(good(5))}


def pct(rows, n=8):
    return min(
        sum(separates(m, a, b) for m in rows) for a, b in combinations(range(n), 2)
    )


def parity():
    masks = (51, 60, 170)
    basic = [51, 60, 170, 51 ^ 60, 51 ^ 170, 60 ^ 170]
    assert {
        sum(((m >> a) & 1) << i for i, m in enumerate(masks)) for a in range(8)
    } == set(range(8))

    def witness(rows):
        return [[score(C, m) for C in ORDERS] for m in rows]

    assert pct(basic) == 3 and pct(basic + [51 ^ 60 ^ 170]) == 4
    old = [51, 60, 21, 51 ^ 60, 51 ^ 21, 60 ^ 21]
    assert pct(old, 6) == 3
    return {
        "new": basic,
        "old": old,
        "cross": witness(basic),
        "old_cross": witness(old),
    }


# Pair lists with multiplicity two for weights 1. Others have weight 1/2.
A = "01 02 17 26 67"
B = "02 06 23 35 57 67"
C = B + " 45 45"
D = "13 14 35 45 67 67"
E = "13 17 37 45 45 67 67"
F = "02 17 35 45 45 57 67 67"


def bound(M, weights):
    pairs = [tuple(map(int, m)) for m in weights.split()]
    excess = {
        str(m): k for m in M if (k := sum(separates(m, *p) for p in pairs) - 2) > 0
    }
    offset = sum(k * M[int(m)] for m, k in excess.items())
    return [len(pairs), offset, excess]


def paid(M, p, tasks):
    from itertools import combinations_with_replacement

    def add(rows, d, pairs):
        available = Counter(M)
        available.subtract(rows)
        assert min(available.values()) >= 0
        diff = [
            (a, b, r)
            for a, b in pairs
            if (r := d - sum(separates(m, a, b) for m in rows)) > 0
        ]
        if not diff:
            return []
        types = {}
        for m, v in sorted(available.items()):
            key = tuple(separates(m, a, b) for a, b, _ in diff)
            if any(key) and v:
                types.setdefault(key, []).extend([m] * min(d, v))
        for n in range(max(t[2] for t in diff), 9):
            for cuts in combinations_with_replacement(types, n):
                use = Counter(cuts)
                if any(step > len(types[k]) for k, step in use.items()):
                    continue
                if all(
                    sum(k[j] for k in cuts) >= r for j, (_, _, r) in enumerate(diff)
                ):
                    return [m for k, step in use.items() for m in types[k][:step]]
        raise AssertionError("price above test ceiling")

    out = {}
    for task, pairs in tasks.items():
        out[task] = []
        for d, entry in enumerate(p[task], 1):
            ids = [m for m in entry]
            extra = add(ids, d, pairs)
            assert all(
                sum(separates(m, i, j) for m in ids + extra) >= d for i, j in pairs
            )
            out[task].append([ids, extra])
    return out


def before(data):
    from ..fiftynine._supports import OUT, load

    prices = load(OUT / "supports.json")["prices"]
    codes = {
        n: int(i) for i, (_, labels) in data["columns"].items() for n in labels
    } | data["special"]
    tasks = {
        "client": [(i, j) for i, j in ALL if i // 2 != j // 2],
        "edit": [(i, j) for i, j in ALL if (i ^ j) & 1],
        "joint": ALL,
    }
    out = {}
    for label, M in list(menus(data))[:3]:
        p = {}
        for task in tasks:
            p[task] = []
            for trial in prices[label][task]:
                rows = []
                for short, name in trial["labels"]:
                    assert codes[name] & 63 == short
                    rows.append(codes[name])
                p[task].append(rows)
        out[label] = paid(M, p, tasks)
    return out


def joint(data, table):
    proof = {}
    for i, (label, M) in enumerate(menus(data)):
        template = max(0, i - 2) if i >= 3 else i
        keys, rows = table[template]
        assert len(set(keys)) == len(keys)
        assert set(keys) <= set(M)
        cap = min(sum(v for m, v in M.items() if separates(m, a, b)) for a, b in ALL)
        assert cap == len(rows)
        lower = [bound(M, w) for w in ([A, B, C] if i == 0 else [D, E, F])]
        if i:
            # Three bits on eight objects would require all columns balanced.
            assert not any(m.bit_count() == 4 and separates(m, 0, 1) for m in M)
        for d, row in enumerate(rows, 1):
            price = max((k * d - b + 1) // 2 for k, b, _ in lower)
            assert all(
                type(v) is int and 0 <= v <= M[m]
                for m, v in zip(keys, row, strict=True)
            )
            assert sum(row) == max(price, 4 if i else 0)
            for a, b in ALL:
                assert (
                    sum(n for m, n in zip(keys, row, strict=True) if separates(m, a, b))
                    >= d
                )
        proof[label] = {"cap": cap, "lines": lower, "first": [sum(t) for t in rows[:4]]}
    return proof


def generate(data):
    # Optional discovery mode. Primal solutions only. The integer verification
    # accepts any list with the proven price and requires no optimizer.
    import numpy as np
    from scipy.optimize import Bounds, LinearConstraint, milp

    out = []
    for _, M in list(menus(data))[:3]:
        H = np.array([[separates(m, a, b) for m in M] for a, b in ALL])
        counts = np.array(list(M.values()))
        rows = []
        for d in range(1, 1 + int(min(H @ counts))):
            ans = milp(
                c=np.ones(len(M)),
                constraints=LinearConstraint(H, d, np.inf),
                bounds=Bounds(0, counts),
                integrality=1,
                options={"mip_rel_gap": 0},
            )
            rows.append([round(x) for x in ans.x])
        out.append([list(M), rows])
    joint(data, out)
    return out


def run(data, table):
    return {
        "gaps": {k: compare(v) for k, v in menus(data)},
        "parity": parity(),
        "paid": before(data),
        "whole": joint(data, table),
    }


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    cli.add_argument("--input", type=Path, default=BASE)
    cli.add_argument(
        "--purchases", type=Path, default=BASE.with_name("cuts_witness.json")
    )
    cli.add_argument("--synthesize", action="store_true")
    args = cli.parse_args()
    data = json.loads(args.input.read_text())
    answer = (
        generate(data)
        if args.synthesize
        else run(data, json.loads(args.purchases.read_text()))
    )
    args.out.write_text(
        json.dumps(answer, sort_keys=True, indent=None if args.synthesize else 2) + "\n"
    )
