"""One marked cut on a long line or no measurement on uniform simplifications."""

import argparse
import json
from collections import Counter
from itertools import combinations
from pathlib import Path

from .movement_sites import boards, covers, decode


def uniform(degrees):
    # Guess the independent-pair total. A point above half the mass must be
    # the whole least-degree group, so at most one exceptional choice is needed.
    n = len(degrees)
    counts = Counter(degrees)
    wins = []
    for p in range(n * (n - 1) // 2 + 1):
        for large in [False, True]:
            weights = []
            for d, m in sorted(counts.items()):
                bigger = large and d == min(counts)
                w = next(
                    (
                        x
                        for x in range(1, m + 1)
                        if m % x == 0 and (x * 2 > n) == bigger and p - x * (n - x) == d
                    ),
                    0,
                )
                if not w:
                    break
                weights.extend([(d, n - w)] * m)
            if len(weights) == n and sum(y for x, y in weights) == 2 * p:
                wins.append(weights)
    assert len(wins) == 1
    return wins[0]


def anchored(rows, mass):
    # rows carry degree and number of successful pairs at the marked cut.
    n = len(rows)
    t = n - mass
    counts = Counter(d for d, x in rows if x == t)
    inner = Counter({d: k % mass for d, k in counts.items() if k % mass})
    if not inner:
        inner[max(counts)] = mass
    assert sum(inner.values()) == mass
    allrows = Counter((d, x) for d, x in rows)
    for d, k in inner.items():
        allrows[d, t] -= k
    outside = list(allrows.elements())
    assert len(outside) == t
    pairs = (t * t - sum(n - x for d, x in outside)) // 2
    corrected = []
    result = list(outside)
    for d, k in inner.items():
        upper = mass - (d - pairs) // t
        h = k % upper
        if h:
            corrected.append([d, upper, h])
            result.extend([(d, n - h)] * h)
        result.extend([(d, n - upper)] * (k - h))
    assert len(corrected) <= 1
    return sorted(result), corrected


def check(jobs):
    m = len(jobs)
    triples = [t for t in combinations(range(m), 3) if covers(jobs, t)]
    if not triples:
        return
    active = sorted(set().union(*triples))
    n = len(active)
    pairs = {p for t in triples for p in combinations(t, 2)}
    deg = Counter(i for t in triples for i in t)
    partners = Counter(i for p in pairs for i in p)
    truth = sorted((deg[i], partners[i]) for i in active)
    result = decode(truth)
    _a, b, c, h = result
    if not b and not c:
        assert uniform([d for d, x in truth]) == truth
        return [jobs, result, []]
    expected = Counter(sum(line) + h for line in (b, c) if line)
    certificates = {}
    for s in range(m - 2):
        eligible = {i for i in active if jobs[i][0] - 1 <= s <= jobs[i][1]}
        fresh = [(a + int(a > s + 1), b + int(b >= s)) for a, b in jobs]
        accepted = {p for p in combinations(range(m), 2) if covers(fresh, p)}
        if accepted == pairs or not any(eligible.issuperset(p) for p in pairs):
            continue
        plane = frozenset(i for p in pairs - accepted for i in p)
        if not any(
            all(p in pairs for p in combinations(t, 2))
            for t in combinations(sorted(plane), 3)
        ):
            continue
        obs = Counter(i for p in accepted for i in p)
        readings = sorted((deg[i], obs[i]) for i in active)
        mark = min(eligible)
        assert n - obs[mark] == len(plane)
        actual, delta = anchored(readings, len(plane))
        assert actual == truth
        certificates.setdefault(plane, [s, mark, len(plane), readings, delta])
    assert Counter(map(len, certificates)) == expected
    return [jobs, result, list(certificates.values())]


def run():
    freq = Counter()
    first = {}
    for jobs in boards(3):
        q = check(jobs)
        if q:
            key = len(q[2])
            freq[key] += 1
            first.setdefault(key, q)
    probes = []
    for h in (1, 2, 7):
        # Two long lines of masses 2+h, sharing the class of size h.
        # A whole-board interval can be replaced into either end.
        jobs = [(1, 1)] * 2 + [(h + 1, h + 1)] * 2 + [(1, h + 1)] * h
        probes.append(check(jobs))
    return {
        "charges": sorted(freq.items()),
        "examples": list(first.values()),
        "probes": probes,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
