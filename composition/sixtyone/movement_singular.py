"""Ambiguous local readings, a global two-number inverse and actual extra sites."""

import argparse
import json
from collections import Counter
from itertools import combinations
from math import comb, lcm
from pathlib import Path

from ..fiftyseven.rightsets import read
from . import movement_classes as c
from .movement_moments import sums


def exceptional(t):
    # With t fixed the moment coefficient vanishes at XY=2t(t+1).
    p = t * (t + 1)
    out = []
    for a in range(1, t + 1):
        y, r = divmod(2 * p, a + t)
        b = y - t
        if r == 0 and 1 <= b <= a:
            n = a + b + t
            u, v, w = sums(n, a, b)
            S = n + t
            assert (u, v) == (3 * p, p * (5 * t + 1))
            assert w == p * ((9 * t + 3) * S - S * S - 8 * p - (t + 1) ** 2)
            assert sums(n + 1, a, b)[0] - u == 2 * n
            out.append((n, a, b, w))
    return out


def family(q):
    p = list(range(3 * q // 2 + 1, 2 * q, 2))
    h = lcm(*p)
    j = next(z for z in range(q + 1, 2 * q + 1) if z * h % q == 1)
    t = j * h - 1
    shapes = []
    for i in p:
        x = i * t // q
        y = 2 * q * (t + 1) // i
        assert t < y < x and x * y == 2 * t * (t + 1)
        shapes.append((x + y - t, x - t, y - t))
    moments = [sums(*s) for s in shapes]
    assert len({x[:2] for x in moments}) == 1
    assert len({x[2] for x in moments}) == len(shapes) == q // 4
    assert max(n + 1 for n, _, _ in shapes) <= 4 * q * 2 ** (4 * q)
    return [q, t, shapes]


def obs(model):
    table = c.histogram(*model)
    return sorted((sum(r) // 2, len(r) - r.count(0)) for r in table)


def decode(views):
    # No vertex names and no pair-count histograms.
    counts = Counter((len(views) - n, d) for d, n in views)
    assert all(v % w == 0 for (w, _), v in counts.items())
    points = [(w, d) for (w, d), v in counts.items() for _ in range(v // w)]
    total = sum(x[0] * y[0] for x, y in combinations(points, 2))
    member = []
    outside = []
    for w, d in points:
        defect = total - w * (len(views) - w) - d
        assert defect >= 0
        (member if defect else outside).append(w)
    q = tuple(sorted(outside))
    member = tuple(sorted(member))
    if not member:
        return c.key(q, (), (), 0)
    candidates = []
    if len(member) >= 3 and q:
        candidates.append((q, member, (), 0))
    for h in sorted({0, *member}):
        rest = list(member)
        if h:
            rest.remove(h)
        a = rest.count(1)
        heavy = rest[a:]
        if len(heavy) > 2:
            continue
        for t in range(a + 1):
            for i in range(len(heavy) + 1):
                left = (1,) * t + tuple(heavy[:i])
                right = (1,) * (a - t) + tuple(heavy[i:])
                if min(len(left), len(right)) + int(bool(h)) < 3:
                    continue
                if max(i, len(heavy) - i) > 1:
                    continue
                candidates.append((q, left, right, h))
    win = {
        tuple(tuple(v) if isinstance(v, list) else v for v in c.key(*m))
        for m in candidates
        if obs(m) == views
    }
    assert len(win) == 1
    return c.key(*win.pop())


def covers(jobs, omit):
    done = 0
    for i in sorted(range(len(jobs)), key=lambda i: jobs[i][1]):
        if i not in omit:
            a, b = jobs[i]
            free = ((1 << (b + 1)) - (1 << a)) & ~done
            if not free:
                return False
            done |= free & -free
    return True


def marked(m, n, a, b):
    # Physically realize one star. Check the actual intervals after each pair.
    r = m - 3
    jobs = (
        [(1, r)]
        + [(1, n - b - 1)] * a
        + [(a, n - 2)] * b
        + [(a, n - b - 1)] * (n - a - b)
        + [(j, j) for j in range(n - 1, r + 1)]
    )
    assert len(jobs) == m and min(y - x for x, y in jobs) >= 0
    counts = [0] * m
    for i, j in combinations(range(1, m), 2):
        if covers(jobs, (0, i, j)):
            counts[i] += 1
            counts[j] += 1
    assert tuple(sum(x**k for x in counts) for k in (1, 2, 3)) == sums(n, a, b)
    return sorted(Counter(counts[1:]).items())


def boards(jobs):
    m = len(jobs)
    r = m - 3
    triples = {t for t in combinations(range(m), 3) if covers(jobs, t)}
    assert triples
    assert (
        decode(
            sorted(
                (
                    sum(i in t for t in triples),
                    len({j for t in triples if i in t for j in t if i != j}),
                )
                for i in range(m)
                if any(i in t for t in triples)
            )
        )
        is not None
    )
    pairs = {p for t in triples for p in combinations(t, 2)}
    moves = []
    visible = []
    for s in range(r + 1):
        lifted = [(a + int(a > s + 1), b + int(b >= s)) for a, b in jobs] + [
            (s + 1, s + 1)
        ]
        assert {t for t in combinations(range(m), 3) if covers(lifted, t)} == triples
        accepted = {p for p in combinations(range(m), 2) if covers(lifted, (*p, m))}
        eligible = {i for i, (a, b) in enumerate(jobs) if a - 1 <= s <= b}
        assert accepted == {
            tuple(j for j in t if j != z) for t in triples for z in t if z in eligible
        }
        moves.append(accepted)
        visible.append(eligible)
    records = []
    for k in (1, 2, 3):
        wins = []
        for cuts in combinations(range(r + 1), k):
            seen = set().union(*(visible[i] for i in cuts))
            total = set().union(*(moves[i] for i in cuts))
            assert (total == pairs) == any(seen.issuperset(t) for t in triples)
            if total == pairs:
                wins.append(cuts)
        records.append([len(wins), wins[:1]])
    return [jobs, len(triples), len(pairs), [len(x) for x in moves], records]


def run():
    earliest = {}
    old = []
    for t in range(1, 151):
        a = exceptional(t)
        for k, r in enumerate(a, 1):
            record = (r[0], t, a[:k])
            earliest[k] = min(record, earliest.get(k, record))
        short = [v for v in a if v[0] <= 65]
        if len(short) > 1:
            old.append([t, short])
    assert sum(comb(len(a), 2) for t, a in old) == 12
    early = []
    for k in (2, 3, 4):
        n, t, models = earliest[k]
        early.append([n + 1, t, models, [marked(n + 1, *s[:3]) for s in models]])
    census = []
    for n in range(3, 10):
        count = 0
        for m in c.prior.models(n):
            if c.prior.contracts(*m):
                assert decode(obs(m)) == c.key(*m)
                count += 1
        census.append(count)
    examples = read("movement_moments", 61)["local"][0]
    probes = [a[0] for a in examples] + [
        [(1, 1)] * 2 + [(2, 2)] * 2 + [(3, 3)] * 2,
        [(1, 1)] * 2 + [(2, 2)] + [(3, 3)] * 2 + [(4, 4)] + [(5, 5)] * 2,
    ]
    return {
        "first": early,
        "through65": old,
        "powers": [family(q) for q in (8, 16, 32, 64)],
        "models": census,
        "physical": [boards(q) for q in probes],
    }


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", type=Path, required=True)
    p.parse_args().out.write_text(json.dumps(run(), sort_keys=True, indent=2) + "\n")
