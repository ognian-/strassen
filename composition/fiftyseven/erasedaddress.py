"""Physical displaced masks, a single loss and common-start bundles."""

from collections import Counter, defaultdict
from itertools import combinations
from time import perf_counter

import numpy as np

from ..fiftyfive._ulamsites import primes, rings
from ..fiftysix.physicalodd import segment
from ..fiftysix.siteaddress import schedules, table
from ..fortyseven.common import get, past
from ._address import setup
from .commonlist import BANDS, PAIRS

REQUIRES = ("allfreq", "moreaddresses")


def census(n, a, b, plans):
    m = n // 2
    _, masks, _, _, ok = table(m)
    lookup = np.zeros(1 << n, dtype=bool)
    lookup[masks] = True
    small = list(map(int, np.flatnonzero(primes(2 * b + 2))))
    counts = defaultdict(lambda: np.zeros(1 << n, dtype=np.int64))
    witnesses = defaultdict(dict)
    for r, h in rings(a, b, m):
        p = segment((2 * r - 1) ** 2 + 1, 8 * r + 1, small)
        starts = np.arange(h // 2)
        for key, v in plans.items():
            big = h // (12 * 2 ** (n - v.count(0)))
            for level, delta in enumerate((6, 6 * big)):
                assert h % 4 == 0 and 0 < sum(v) * delta < h // 2
                i = (np.arange(n) * h + delta * np.array(v))[:, None] + starts
                X = (1 << np.arange(n)) @ p[i]
                Y = (1 << np.arange(n)) @ p[i + 1]
                box = key, f"{a}/{level}/{h % 6}"
                assert not X[0] and not Y[-1] and np.array_equal(X[1:], Y[:-1])
                counts[box] += np.bincount(X, minlength=1 << n)
                for j in np.flatnonzero(lookup[X]):
                    witnesses[box].setdefault(int(X[j]), [r, int(j + 1)])
    output = defaultdict(dict)
    for (name, box), hist in counts.items():
        subset = ok if not box.endswith("/0") else np.ones(len(ok), dtype=bool)
        assert np.all((hist[masks] == 0) | subset)
        visits = hist[masks[subset]]
        single = [
            [int(u), *witnesses[name, box][u]]
            for u in masks[subset & (hist[masks] == 1)]
        ]
        zeros = int(np.sum(visits == 0))
        output[name][box] = {
            "hits": int(visits.sum()),
            "visits": visits.tolist(),
            "absent": zeros,
            "vulnerable": zeros + len(single),
            "worst": zeros + bool(single),
            "single": single,
        }
    return output


def eligible(n):
    _, masks, _, _, ok = table(n // 2)
    return {str(k): masks if k == 0 else masks[ok] for k in (0, 2, 4)}


def bundles(results, pool):
    """Count failed tasks on each portfolio by subset sums of forbidden sets."""
    m = len(pool)
    tasks = []
    permitted = eligible(8)
    for key in sorted(results[pool[0]]):
        cells = [results[name][key] for name in pool]
        singles = [{u: (r, j) for u, r, j in rec["single"]} for rec in cells]
        for j, mask in enumerate(permitted[key[-1]]):
            allowed = 0
            one = {}
            for i, c in enumerate(cells):
                s = c["visits"][j]
                if not s:
                    allowed |= 1 << i
                elif s == 1:
                    one[i] = singles[i][mask]
            tasks.append([key, int(mask), allowed, one])
    cap = 1 << m
    sizes = np.array([i.bit_count() for i in range(cap)])
    data = {}
    for kind in ("intact", "reading", "start"):
        failures = np.zeros(cap, dtype=int)
        impossible = []
        for key, mask, allowed, one in tasks:
            groups = Counter()
            if kind != "intact":
                for i, t in one.items():
                    groups[i if kind == "reading" else t] += 1 << i
            failures[allowed] += 1 - len(groups)
            for k in groups.values():
                failures[allowed | k] += 1
            if cap - 1 in [allowed, *(allowed | k for k in groups.values())]:
                impossible.append([key, mask])
        for r in range(m):
            M = failures.reshape(-1, 2, 1 << r)
            M[:, 0] += M[:, 1]
        assert failures[-1] == len(impossible) and failures[0] == len(tasks)
        policy = []
        for size in range(1, m + 1):
            best = int(min(failures[sizes == size]))
            opts = np.flatnonzero((sizes == size) & (failures == best))
            policy.append(
                [size, best, len(opts), [pool[i] for i in range(m) if opts[0] >> i & 1]]
            )
        data[kind] = {"failed": impossible, "prices": policy}
    return data


def run(times, inputs):
    assert all(v["complete"] for v in get("allfreq", inputs).values())
    larger = get("moreaddresses", inputs)
    old = past(56, "siteaddress")["8"]["profiles"]
    results = {}
    for n in (8, 10, 12):
        start = perf_counter()
        if n == 8:
            plans = {k: v for k, v in schedules(4) if "_" in k}
            assert len(plans) == len(list(combinations(range(8), 2)))
            pool = [k for k in plans if old[k]["all"] == [0, []]]
            assert len(pool) == 16 and set(PAIRS) <= set(pool)
        else:
            rec = larger[str(n)]
            plans = {
                "_".join(map(str, w)): setup(n, rec["picked"], w)
                for w, _stats in rec["raw"]
            }
            pool = list(plans)
        data = {k: {} for k in plans}
        for a, b in BANDS:
            for k, v in census(n, a, b, plans).items():
                data[k].update(v)
        ranking = sorted(
            [
                sum(v["vulnerable"] for v in cells.values()),
                sum(v["absent"] for v in cells.values()),
                sum(v["worst"] for v in cells.values()),
                max(v["worst"] for v in cells.values()),
                k,
            ]
            for k, cells in data.items()
            if k in pool
        )
        results[n] = {
            "masks": {k: v.tolist() for k, v in eligible(n).items()},
            "prices": ranking,
            "cells": data,
        }
        if n == 8:
            results[n]["bundles"] = bundles(data, pool)
        times[str(n)] = perf_counter() - start
    return results
