"""Independent finite centre witnesses and backward continuation equivalence."""

import json
from collections import Counter, defaultdict
from fractions import Fraction
from itertools import product
from pathlib import Path
from unittest import TestCase

from composition.fiftyfive import lastmarks as a
from test_composition55_lastmarks import cross, literal

RECORD = Path(__file__).parent / "artifacts/campaign55/incidencecost.json"


def direction(u):
    r = next((x for x in u if x), 0)
    return tuple(Fraction(x, r) for x in u) if r else ()


def explicit(S, N):
    for w in {direction(v) for v in product(range(-2, 3), repeat=3)} - {()}:
        images = Counter(direction(cross(w, s)) for s in S)
        if () in images or sum(min(2, m) for m in images.values()) < 5:
            continue
        by = {i: direction(cross(w, N[i])) for i in a.Y}

        def covers(J, by=by):
            if not J:
                yield ()
                return
            i = J[0]
            for k, j in enumerate(J[1:], 1):
                if by[i] == by[j]:
                    for m in covers(J[1:k] + J[k + 1 :]):
                        yield ((i, j), *m)

        yield from covers(a.Y)


def backward(good):
    labels = dict.fromkeys(good, 0)
    out = []
    for k in reversed(range(7)):
        by = defaultdict(set)
        for p, l in labels.items():
            by[frozenset(v for e in p for v in e)].add(l)
        out.append(
            [
                len(labels),
                len(by),
                sum(len(t) > 1 for t in by.values()),
                len(set(labels.values())),
                max(map(len, by.values())),
            ]
        )
        moves = defaultdict(set)
        for p, l in labels.items():
            for i, e in enumerate(p):
                moves[p[:i] + p[i + 1 :]].add((e, l))
        keys = {}
        labels = {p: keys.setdefault(frozenset(E), len(keys)) for p, E in moves.items()}
    return out[::-1]


class Incidence(TestCase):
    def test_explicit_and_backward(self):
        for r in json.loads(RECORD.read_text())["panels"]:
            B = tuple(r["B"])
            good = (
                set(explicit(*a.project(B))) if r["strengthened"] else set(literal(B))
            )
            self.assertEqual(len(good), r["accepted"])
            self.assertEqual(backward(good), [v[:5] for v in r["stages"]])
            p, q, s, t = (tuple(map(tuple, w)) for w in r["witness"])
            self.assertEqual({x for e in p for x in e}, {x for e in q for x in e})
            self.assertIn(tuple(sorted(p + s)), good)
            self.assertNotIn(tuple(sorted(q + s)), good)
            self.assertIn(tuple(sorted(q + t)), good)
