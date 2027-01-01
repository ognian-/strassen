"""Decode the two degree measurements while hiding the pair identities."""

import argparse
import json
from collections import Counter
from itertools import combinations, combinations_with_replacement
from pathlib import Path

from .movement_singular import covers, decode


def inverse(mode, readings):
    n = len(readings)
    if mode == "full":
        return sorted(tuple(x) for x in readings)
    if mode == "component":
        q = sum(not x for d, x in readings)
        assert q >= 1
        return sorted((d, n - q if not x else x + q) for d, x in readings)
    assert mode == "two"
    # The upper estimate min(n-x,n-y) can miss only one parallel class.
    est = Counter((d, n - max(x, y)) for d, x, y in readings)
    result = []
    extra = []
    for (d, v), k in sorted(est.items()):
        h = k % v
        result.extend([(d, n - v)] * (k - h))
        if h:
            extra.append([d, h, v])
            result.extend([(d, n - h)] * h)
    assert len(extra) <= 1
    return sorted(result)


def boards(slots):
    possible = [(x, y) for x in range(1, slots + 1) for y in range(x, slots + 1)]
    yield from combinations_with_replacement(possible, slots + 3)


def check(jobs, verify=False):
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
    full = []
    planes = {}
    point = []
    seen = []
    parts = []
    for s in range(m - 2):
        eligible = {i for i in active if jobs[i][0] - 1 <= s <= jobs[i][1]}
        accept = {
            tuple(i for i in t if i != z) for t in triples for z in t if z in eligible
        }
        if verify:
            fresh = [(a + int(a > s + 1), b + int(b >= s)) for a, b in jobs]
            assert accept == {p for p in combinations(range(m), 2) if covers(fresh, p)}
        counts = Counter(i for p in accept for i in p)
        seen.append(counts)
        parts.append(accept)
        if accept == pairs:
            full.append(s)
        elif any(eligible.issuperset(p) for p in pairs):
            planes.setdefault(frozenset(accept), s)
        elif eligible:
            point.append((eligible, s))
    if full:
        mode = "full"
        cuts = full[:1]
    elif len(planes) > 1:
        mode = "two"
        cuts = sorted(planes.values())[:2]
    else:
        mode = "component"
        # Outside the only visible line, or anywhere if no line is visible.
        excluded = set()
        for row in planes:
            excluded.update(i for p in pairs - row for i in p)
        cuts = [next(s for h, s in point if not h & excluded)]
    readings = sorted((deg[i], *(seen[j][i] for j in cuts)) for i in active)
    assert inverse(mode, readings) == truth
    charged = next(
        k
        for k in range(1, 4)
        if any(set().union(*u) == pairs for u in combinations(parts, k))
    )
    if mode == "two":
        flag = any(n - max(seen[j][i] for j in cuts) != n - partners[i] for i in active)
    else:
        flag = False
    return [mode, charged, flag, jobs, cuts, readings, result]


def run():
    freq = Counter()
    first = {}
    for jobs in boards(3):
        q = check(jobs, True)
        if q:
            key = tuple(q[:3])
            freq[key] += 1
            first.setdefault(key, q)
    blocked = [(1, 1)] * 2 + [(2, 2)] + [(3, 3)] * 2 + [(4, 4)] + [(5, 5)] * 2
    probes = [
        check(jobs, True)
        for jobs in [[(1, 1)] * 2 + [(2, 2)] * 2 + [(3, 3)] * 2, blocked]
    ]
    assert [row[:2] for row in probes] == [["two", 2], ["component", 3]]
    return {
        "charges": [[*k, freq[k]] for k in sorted(freq)],
        "first": [first[k] for k in sorted(first)],
        "probes": probes,
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
