"""One physical opening across terminals. Charge advice at both disclosure dates."""

import argparse
import json
from collections import Counter
from itertools import combinations
from math import gcd
from pathlib import Path

from ..fiftyfive import oddmotion as om
from ..fiftyseven._defect import Dual, Repairs
from ..fiftyseven.movement import read
from ..fiftysix import highroute as hr


def setup():
    sites, C, *_ = om.rows(8)
    rows = {om.mask(t): tuple(map(int, C[i])) for i, t in enumerate(sites)}
    dual = Dual(hr.trail(hr.FIRST, rows, 13)[0])
    S = Repairs(dual, rows)
    lost = sorted(dual.free)
    return S, lost


def cover(options, prefix):
    """Minimal message alphabet. Its members are the public initial words."""
    choices = {k: sorted({p[:prefix] for p in v.values()}) for k, v in options.items()}
    few = min(choices.values(), key=len)

    def solve(A, limit):
        if not A:
            return []
        if not limit:
            return
        for p in min(A.values(), key=len):
            q = solve({k: v for k, v in A.items() if p not in v}, limit - 1)
            if q is not None:
                return [p, *q]

    for size in range(1, 16):
        ans = solve(choices, size)
        if ans:
            return ans
    raise ValueError(few)


def solve(S, U, r):
    start = tuple(r["order"]), r["height"]

    def follow(root, depth, h=(), p=()):
        if depth:
            for j, q, g, z in S.children(*root):
                w = z.values
                if any(w[k] for k in U):
                    yield from follow((q, g), depth - 1, (*h, w), (*p, j))
                else:
                    yield from follow((q, g), depth - 1, h, (*p, j))
        else:
            yield h, p

    cases = [(i,) for i in U] + list(combinations(U, 2))
    options = {}
    counts = []
    for d in range(1, 6):
        if len(options) == 105:
            break
        seen = {}
        count = 0
        for h, p in follow(start, d):
            count += 1
            if len(h) >= min(2, d) or (d <= 2 and len(h)):
                seen.setdefault(h, {}).setdefault(p[:2], p)
        counts.append([count, len(seen)])
        for k in cases:
            if k in options:
                continue
            choices = {}
            if len(k) == 1:
                for h, union in seen.items():
                    if gcd(*(w[k[0]] for w in h)) == 1:
                        choices.update(union)
            elif d > 1:
                i, j = k
                for h, union in seen.items():
                    if (
                        gcd(*(x[i] * y[j] - x[j] * y[i] for x, y in combinations(h, 2)))
                        == 2
                    ):
                        choices.update(union)
            if choices:
                options[k] = choices
    assert len(options) == 105
    assert all(len(next(iter(options[i,].values()))) == 2 for i in U)
    singles = {k: v for k, v in options.items() if len(k) == 1}
    pairs = {k: v for k, v in options.items() if len(k) == 2}
    S.children.cache_clear()
    return options, {
        "visits": counts,
        "length": sorted(
            Counter(len(next(iter(v.values()))) for v in options.values()).items()
        ),
        "single": [cover(singles, s) for s in (1, 2)],
        "pair": [cover(pairs, s) for s in (1, 2)],
        "all": [cover(options, s) for s in (1, 2)],
    }


def run():
    S, U = setup()
    models = []
    trial = []
    for entry in read("erased", 57)["ends"]:
        A, row = solve(S, U, entry)
        models.append(A)
        trial.append(row)
    assert len(models) == 14
    cases = sorted(models[0])
    fixed = {}
    terminals = read("erased", 57)["ends"]
    vectors = []
    for A, r, e in zip(models, trial, terminals, strict=True):
        total = (1 << len(cases)) - 1
        menu = sorted(set.union(*(set(v) for v in A.values())))
        allowed = {p: sum((p in A[x]) << i for i, x in enumerate(cases)) for p in menu}
        valid = [
            (p, q) for p, q in combinations(menu, 2) if allowed[p] | allowed[q] == total
        ]
        assert len(valid) == 1
        p, q = valid[0]
        if p not in A[3,]:
            p, q = q, p
        assert p in A[3,] and q not in A[3,]
        assert len(r["all"][0]) == len(r["pair"][0]) == 2
        readings = []
        for u, v in (p, q):
            _, a, h, m = next(
                b for b in S.children(tuple(e["order"]), e["height"]) if b[0] == u
            )
            y = next(b[-1] for b in S.children(a, h) if b[0] == v)
            readings.extend([m.values, y.values])
        vectors.append(readings)
        r["ordered"] = [p, q]
        r["prefix_values"] = [[a[j] for j in U] for a in readings]
        for x in cases:
            if p not in A[x] or q not in A[x]:
                bit = int(p not in A[x])
                assert bit == fixed.setdefault(x, bit)
    # Choose left for either-valid faults. All alleged successes are replayable.
    collisions = []
    for idx, (r, A, Z) in enumerate(zip(trial, models, vectors, strict=True)):
        r["paths"] = [A[x][r["ordered"][fixed.get(x, 0)]] for x in cases]
        seen = {}
        for x in cases:
            legal = [i for i, p in enumerate(r["ordered"]) if p in A[x]]
            if len(legal) == 2:
                continue
            key = (
                len(r["paths"][cases.index(x)]),
                tuple(tuple(a[j] for a in Z) for j in x),
            )
            y, b = seen.setdefault(key, (x, legal[0]))
            if b != legal[0]:
                collisions.append([idx, y, x, key])
                break
    return {
        "cases": cases,
        "U": U,
        "bits": [fixed.get(x, -1) for x in cases],
        "orders": trial,
        "collisions": collisions,
    }


if __name__ == "__main__":
    q = argparse.ArgumentParser()
    q.add_argument("--out", required=True)
    Path(q.parse_args().out).write_text(
        json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n"
    )
