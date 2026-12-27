"""Independent list, palette and obstruction checks on fixed public names."""

import json
from collections import Counter, defaultdict
from itertools import combinations, pairwise
from pathlib import Path
from unittest import TestCase

import numpy as np

from composition.fiftyfour._angular import elements, mask
from composition.fiftyfour._compass import board, book
from composition.fiftyfour._hintcode import assign, cases, common, conflict, project
from composition.fiftyfour._pathpeel import (
    Peel,
    compiler,
    layers,
    reproduce,
    short_words,
)
from composition.fiftyfour.common import past


class Contexts(TestCase):
    def test_dictionary(self):
        B = board("square")
        for t, (count, family) in enumerate(past(54, "tuplehint")["legality"]):
            width, err = family[0]
            if err in ("any", "negative"):
                records = {w for v, w in book()}
            else:
                e = 1 if err == "positive" else 0 if err == "zero" else err
                records = {w for v, w in book() if -e <= v < (1 << width) - e}
            self.assertEqual(len(records), count)
            for ordered in (False, True):
                R = defaultdict(set)
                for w in records:
                    if ordered and len(w) == 1:
                        continue
                    for i in [w[0]] if ordered else range(1, 33):
                        p = w if ordered else (i, *w)
                        key = (t, len(p) - 1, *(B.radius(k, j) for k, j in pairwise(p)))
                        R[key, i].add(p[1:])
                for key, (q, U, E) in cases(ordered).items():
                    if key[0] != t:
                        continue
                    counts = []
                    self.assertEqual(Counter(a for x, a in E), dict(U))
                    for i in range(1, 33):
                        subset = {x for x, a in E if a >> (i - 1) & 1}
                        self.assertEqual(R.pop((key, i), set()), subset)
                        counts.append(len(subset))
                    self.assertEqual(max(counts), q)
                self.assertFalse(R)

    def test_specific_advance(self):
        a = json.loads(
            (
                Path(__file__).parent / "artifacts/campaign54_pilot/shells.json"
            ).read_text()
        )
        q, U, F = cases(False)[0, 2, 2, 2]
        self.assertEqual(q, 62)
        masks = [
            a["exact"]["few_reads"],
            a["exact"]["one_product"],
            a["exact"]["fixed_four"][1],
            a["binary_only"]["mask"],
        ]
        for h, n in zip(masks, [77, 82, 82, 80], strict=True):
            D = common(project(U, h))
            _, size, S = conflict(D, 64)
            self.assertEqual(n, size)
            chosen = [x for x, k in F if k & h in S]
            self.assertEqual(len(chosen), n)
            for x, y in combinations(chosen, 2):
                self.assertTrue(dict(F)[x] & dict(F)[y] & h)
        for k in past(54, "tuplehint")["jump"]:
            if k["through"] != 2:
                continue
            for H in k["parts"]:
                A = mask(i - 1 for i in H)
                _, reply, _ = assign(F, A, q if not k["binary"] else 64)
                for i in H:
                    T = {name: x for x, b, name in reply if b >> (i - 1) & 1}
                    self.assertEqual(
                        set(T.values()), {x for x, b in F if b >> (i - 1) & 1}
                    )

    def test_pricing_identity(self):
        task = past(54, "tuplehint")
        self.assertEqual(sum(len(task[k]) for k in ("jump", "ordered")), 42)
        for h, key in [("jump", (2, 3, 3)), ("ordered", (2, 2))]:
            E = {
                t["through"]: t["budget"]
                for t in task[h]
                if not t["binary"] and t["case"] == 0
            }
            self.assertEqual([E[n] for n in range(1, len(E))] + [E[None]], list(key))
        s = next(r for r in task["jump"] if r["case"] == 5 and not r["binary"])
        self.assertEqual(s["budget"], 4)
        H, (key, q, d, z, W) = next(t for t in s["other"] if t[1][2] > 1)
        self.assertEqual((q, d, z), (62, 2, 125))
        E = Counter(a & mask(i - 1 for i in H) for x, a in cases(False)[tuple(key)][2])
        self.assertEqual(sum(E[a] * w for a, v, w in W), z)
        self.assertTrue(all(E[a] == v for a, v, w in W))
        for (a, v, w), (b, u, h) in combinations(W, 2):
            self.assertTrue(a & b or w + h <= 2)
        for (a, *_), (b, *_), (c, *_) in combinations(W, 3):
            self.assertTrue((a & b) | (b & c) | (a & c))


class SymmetricCounts(TestCase):
    def test_same_vectors(self):
        for o in (False, True):
            for w, q, U in short_words(o, 2 if o else 3, False):
                a, S, _ = cases(o)[0, len(w), *w]
                self.assertEqual((a, S), (q, U))
        obs = past(54, "pathpeel")
        self.assertEqual([obs[key]["first_four"] for key in ("exact", "width")], [4, 6])
        self.assertEqual(obs["vectors"], 2391396)
        self.assertEqual(obs["residual_tests"], 30 * obs["vectors"])

    def test_counting_recurrence(self):
        B = board("square")
        S = {(1,) * 32}
        for k, X in zip(range(5), layers()):
            self.assertEqual(len(X), len(S))
            self.assertEqual(set(map(tuple, X)), S)
            S = {
                tuple(
                    sum(v[j - 1] for j in range(i + 1, 33) if B.radius(i, j) == r)
                    for i in range(1, 33)
                )
                for r in range(1, 6)
                for v in S
            }
            S.discard((0,) * 32)

    def test_residuals(self):
        rng = np.random.default_rng(550192)
        with compiler() as lib:
            core = Peel(lib)
            for _ in range(15):
                R = rng.integers(0, 2, size=(32, 32))
                G = tuple(
                    mask(map(int, np.flatnonzero(g))) for g in (R + R.T + np.eye(32))
                )
                X = rng.integers(0, 15, size=(40, 32), dtype=np.int16)
                Q = rng.integers(60, 300, size=40, dtype=np.int16)
                Y = core.residual(X, Q, G)
                for v, q, z in zip(X, Q, Y, strict=True):
                    c, slots = reproduce(G, v, int(q))
                    self.assertEqual(c, int(z))
                    if not c:
                        for i, j in combinations(range(32), 2):
                            if j in elements(G[i]):
                                self.assertFalse(slots[i] & slots[j])
                    else:
                        for i in elements(c):
                            self.assertGreater(sum(v[j] for j in elements(c & G[i])), q)
