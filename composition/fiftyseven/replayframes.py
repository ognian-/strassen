"""Loss, the descent statistic, and all one-step changes of a receiving list."""

from math import comb, gcd

import gmpy2 as gm

from ..fortyseven.common import get
from ._descent import change, initial, measure
from ._recoverframe import install
from .descent import cost
from .readpuncture import check

REQUIRES = ("puncture", "descent", "readpuncture")


def covering(g, C, primes):
    # All minimum covers in the necessary small fields, in physical row order.
    deficits = [(j, p) for j, x in enumerate(g) for p in primes if not x % p]
    available = [sum(1 << i for i, v in enumerate(C) if v[j] % p) for j, p in deficits]
    offered = [
        sum(1 << j for j, t in enumerate(available) if t >> i & 1)
        for i in range(len(C))
    ]
    root = (1 << len(C)) - 1
    problem = (1 << len(deficits)) - 1
    for size in range(1, len(C) + 1):
        outcomes = []

        def visit(allowed, left, need, chosen, outcomes=outcomes):
            if allowed.bit_count() < left:
                return
            if not need:
                assert not left
                outcomes.append(sorted(chosen))
                return
            if left == 1:
                cand = allowed
                while cand and need:
                    v = need & -need
                    cand &= available[v.bit_length() - 1]
                    need ^= v
                while cand:
                    v = cand & -cand
                    outcomes.append(sorted([*chosen, v.bit_length() - 1]))
                    cand ^= v
                return
            best = allowed
            pending = need
            while pending:
                v = pending & -pending
                pending ^= v
                cand = allowed & available[v.bit_length() - 1]
                if not cand:
                    return
                if cand.bit_count() < best.bit_count():
                    best = cand
            while best:
                v = best & -best
                best ^= v
                i = v.bit_length() - 1
                allowed ^= v
                visit(allowed, left - 1, need & ~offered[i], [*chosen, i])

        visit(root, size, problem, [])
        if outcomes:
            assert len(outcomes) == len(set(map(tuple, outcomes))) <= comb(len(C), size)
            full = sum(
                all(gcd(r, *(C[i][j] for i in S)) == 1 for j, r in enumerate(g))
                for S in outcomes
            )
            return [size, len(outcomes), full]
    raise ValueError("uncovered parity obligation")


def erasure(g, C, new):
    buy, records = install([int(x) for x in g], [[int(x) for x in y] for y in C])
    assert all(gcd(r, *(C[i][j] for i in buy)) == 1 for j, r in enumerate(g))
    return {
        "size": len(buy),
        "chosen": [new[i] for i in buy],
        "accounts": records,
        "parity": covering(g, C, [2]),
        "two_three": covering(g, C, [2, 3]),
    }


def local(p, table, record):
    W, old, new, g, C, targets = initial(p, record)
    h = [gm.mpz(v) for v in g]
    a = [[gm.mpz(w) for w in v] for v in C + targets]
    count = len(new)
    reports = [{"step": 0, "score": cost(h), "buy": erasure(h, a[:count], new)}]
    for step, (j, i, x, y, *_) in enumerate(table["path"], 1):
        assert old[j] == x and new[i] == y
        h = change(h, a, i, j)
        old[j], new[i] = new[i], old[j]
        if step in [len(table["path"]) - 2, len(table["path"])]:
            check(h, W, old)
            if step == len(table["path"]) - 2:
                assert (
                    old == table["local"]["installed"]
                    and h == table["local"]["relation"]
                )
            m = measure(h, a[count:])
            assert any(
                q["step"] == step and q["population"] == m for q in table["panels"]
            )
            reports.append(
                {"step": step, "score": cost(h), "buy": erasure(h, a[:count], new)}
            )
    assert old == table["end"]
    return reports


def run(times, inputs):
    result = {}
    P = get("puncture", inputs)
    T = get("descent", inputs)
    first = get("readpuncture", inputs)
    for k in ("6", "7"):
        result[k] = {
            "original": first[k][0]["erasure"]["price"],
            "after_one": first[k][1]["erasure"]["price"],
            "later": local(int(k), T[k], P[k]),
        }
    return result
