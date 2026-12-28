"""Actual address displacements with independent and tied terminal shifts."""

from collections import defaultdict
from functools import cache
from itertools import combinations
from time import perf_counter

import numpy as np
from sympy import Matrix

from ..fiftyfive._ulamsites import primes, rings
from ..fiftyfive.ulamrank import smith
from .physicalodd import segment
from .splitdegree import partial
from .wavekeys import BANDS


def schedules(m):
    n = 2 * m
    yield "base", (0,) * n
    for s in (1, 2):
        for S in combinations(range(n), s):
            yield (
                "_".join(map(str, S)),
                tuple((1 << S.index(i)) if i in S else 0 for i in range(n)),
            )
    for k in range(1, n):
        yield f"tied{k}", (0,) * k + (1,) * (n - k)


@cache
def table(m):
    n = 2 * m
    P, C = partial(n, m)
    T = np.array(P)
    M = (1 << T).sum(axis=1)
    D = np.array(
        [[int(set(w) <= set(x)) for x in P] for w in combinations(range(n), m - 1)]
    )
    allowed = np.array([len({i % 3 for i in w}) < 3 for w in P])
    return T, M, C, D, allowed


def raw(D, Y):
    reps = {}
    cols = []
    for j, key in enumerate(Y):
        if key in reps:
            cols.append(D[:, j] - D[:, reps[key]])
        else:
            reps[key] = j
    factors = smith(Matrix(np.array(cols))) if cols else []
    return [len(Y) - len(reps) - len(factors), [x for x in factors if x > 1]]


def review(m, v):
    T, _, C, D, allowed = table(m)
    Y = (np.arange(2 * m) * 1000 + v)[T].sum(axis=1)
    _, idx = np.unique(Y, return_inverse=True)
    U = np.zeros((idx.max() + 1, C.shape[1]), dtype=np.int64)
    np.add.at(U, idx, C)
    s = smith(Matrix(U))
    return {
        "unknowns": [C.shape[1] - len(s), [x for x in s if x > 1]],
        "all": raw(D, Y),
        "allowed": raw(D[:, allowed], Y[allowed]),
    }


def minima(m):
    n = 2 * m
    policy = {}
    for b in range(n + 1):
        for S in combinations(range(n), b):
            if tuple(n - 1 - j for j in reversed(S)) < S:
                continue
            v = tuple((1 << S.index(i)) if i in S else 0 for i in range(n))
            for key, (loss, rem) in review(m, v).items():
                if not loss:
                    policy.setdefault(key + "/rank", S)
                    if not rem:
                        policy.setdefault(key + "/unit", S)
        if len(policy) == 6:
            break
    assert len(policy) == 6
    return policy


def observe(m, a, b, keep):
    n = 2 * m
    _, masks, _, _, ok = table(m)
    lookup = np.zeros(1 << n, dtype=bool)
    lookup[masks] = True
    small = list(map(int, np.flatnonzero(primes(2 * b + 2))))
    counts = defaultdict(lambda: np.zeros(1 << n, dtype=np.int64))
    witnesses = defaultdict(dict)
    for r, h in rings(a, b, m):
        p = segment((2 * r - 1) ** 2 + 1, 8 * r + 1, small)
        plans = list(schedules(m))
        starts = np.arange(h // 2)
        for large in (False, True):
            delta = 6 * (h // 48 if large else 1)
            assert h % 4 == 0 and 3 * delta < h // 2
            for key, v in plans:
                i = (np.arange(n) * h + delta * np.array(v))[:, None] + starts
                X = (1 << np.arange(n)) @ p[i]
                Y = (1 << np.arange(n)) @ p[i + 1]
                box = f"{int(large)}/{key}/{h % 6}"
                # Centre two uses one less start on every nonzero word.
                assert not X[0] and not Y[-1] and np.array_equal(X[1:], Y[:-1])
                counts[box] += np.bincount(X, minlength=1 << n)
                if key in keep:
                    bank = witnesses[box]
                    for j in np.flatnonzero(lookup[X]):
                        bank.setdefault(int(X[j]), [r, int(j + 1)])
    records = {}
    for box, hist in counts.items():
        subset = ok if not box.endswith("/0") else np.ones(len(ok), dtype=bool)
        hit = hist[masks] > 0
        assert np.all(~hit | subset)
        lost = masks[subset & ~hit]
        visits = hist[masks[subset]]
        records[box] = [int(visits.sum()), int(visits.min()), lost.tolist()]
        if box in witnesses:
            assert set(witnesses[box]) == set(masks[hit])
    return {
        "visits": records,
        "labels": {k: sorted(v.items()) for k, v in witnesses.items()},
    }


def run(times, inputs):
    result = {}
    for m in (3, 4):
        stamp = perf_counter()
        policy = minima(m)
        keep = {"base", *("_".join(map(str, S)) for S in policy.values() if S)}
        if m == 4:
            keep.update(("2_4", "3_5"))
        rec = {
            "minima": policy,
            "profiles": {key: review(m, v) for key, v in schedules(m)},
            "bands": {},
        }
        times[f"profiles{m}"] = perf_counter() - stamp
        for a, b in BANDS:
            stamp = perf_counter()
            rec["bands"][a] = observe(m, a, b, keep)
            times[f"actual{m}_{a}"] = perf_counter() - stamp
        rec["fully_supported"] = [
            k
            for k, q in rec["profiles"].items()
            if q["all"] == [0, []]
            and all(
                not row["visits"][f"{w}/{k}/{s}"][2]
                for row in rec["bands"].values()
                for w in (0, 1)
                for s in (0, 2, 4)
            )
        ]
        if m == 4:
            assert rec["fully_supported"] == ["2_4", "3_5"]
        result[2 * m] = rec
    return result
