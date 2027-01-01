import functools
import operator
from itertools import combinations
from unittest import TestCase

from composition.fortyseven.common import past


def rank(M):
    vectors = {}
    for c in M:
        w = list(c)
        for i, k in enumerate(w):
            k = w[i] % 101
            if not k:
                continue
            if i in vectors:
                w = [(a - k * b) % 101 for a, b in zip(w, vectors[i])]
            else:
                vectors[i] = [x * pow(k, -1, 101) % 101 for x in w]
                break
    return len(vectors)


class Choices(TestCase):
    def test_code(self):
        D = past(65, "choicesfour")
        U = D["cell"]
        self.assertEqual(len(U), 256)
        self.assertEqual(min((a ^ b).bit_count() for a, b in combinations(U, 2)), 5)
        self.assertEqual(len({x ^ t for x in U for t in D["shifts"]}), 1 << 15)
        self.assertEqual(
            sum(m[3] for q, _, _, cases in D["erasures"] if q == 9 for _, m in cases),
            10,
        )

    def test_classes(self):
        for _, raw, groups in past(65, "choicestags"):
            for k, normal, early in groups:
                self.assertEqual([normal[0], early[0]], [2 * k + (k == 3), 2 * k + 2])
                for n, h, i, _ in (normal, early):
                    self.assertEqual(sum(map(abs, h)), n)
                    for q in raw:
                        a = q[i] * h[i]
                        b = sum(x * y for x, y in zip(q, h)) - a
                        self.assertGreaterEqual(max(abs(a + b), abs(a) + abs(b) - 2), k)

    def test_commutation(self):
        ledger = past(65, "choicesphysical")
        H = past(65, "choicescommute")
        self.assertEqual(H["counts"], [4137175, 2644899, 61377, 35619])
        self.assertEqual(ledger["remaining"], [])
        self.assertEqual(sum(n for i, q, b, n, d in ledger["table"]), 227579)
        self.assertEqual([[i, q] for i, q, b, n, d in ledger["table"] if q], H["by"])
        self.assertFalse(any(b for i, q, b, n, d in ledger["table"]))
        self.assertEqual(max(d for i, q, b, n, d in ledger["table"]), 102)

    def test_losses(self):
        for t, menus in past(65, "choicesloss"):
            for held, sizes, tables in menus:
                for classes, pairs in tables:
                    self.assertEqual(
                        sorted(functools.reduce(operator.iadd, classes, [])),
                        list(range({42: 2, 43: 16, 44: 64}[t])),
                    )
                    self.assertEqual(len(pairs), len(classes) * (len(classes) - 1) // 2)
                    self.assertTrue(all(i < j and u != v for i, j, x, y, u, v in pairs))
                if not held and t == 43:
                    self.assertEqual([len(c) for c, p in tables], [1, 8, 12, 1, 3, 12])

    def test_expense(self):
        V = past(65, "choicestwo")
        self.assertEqual({p for i, p, v in V["interrupted"]}, {31})
        starts = {}
        for h, mixed, k, w, b in V["runs"]:
            self.assertEqual(len(w), 60 + 2 * ((k - 14) // 2))
            self.assertEqual((len(b), max(b)), (len(w) + 1, 26))
            self.assertEqual(
                sum(b), 656 + 26 * (31 + 2 * ((k - 14) // 2)) - (8 if k % 2 else 22)
            )
            u = h + 22 + (not mixed and h % 2 == 0)
            if k == h:
                starts[h, mixed] = (w[:u], b[: u + 1])
            self.assertEqual(starts[h, mixed], (w[:u], b[: u + 1]))

    def test_fees(self):
        groups = past(65, "choiceschain")
        lengths = []
        for (trials, Q, _), runs in groups:
            old = []
            success = []
            for q, t, r, k, _, _, *z in runs:
                if t < 0:
                    continue
                W, x, A, raw = z
                self.assertEqual(W[: len(old)], old)
                self.assertEqual(rank(A), r)
                self.assertEqual(sum(sum(row) * f for row, f in zip(A, W)), 4 * q * raw)
                for i, v in enumerate(x):
                    self.assertEqual(sum(f * c[i] for f, c in zip(W, A)) % Q, v % Q)
                old = W
                success.append(q)
            lengths.append(success)
        self.assertEqual(lengths[-1], list(range(2, 10)))
        self.assertTrue(set(range(4, 10)) <= set(lengths[0]))

    def test_odd(self):
        V = past(65, "choicessix")
        self.assertEqual(len(V), 90)
        self.assertEqual([sum(z[0]) for _, _, z in V[:4]], [30, 226, 2280, 2688])
        F = past(65, "choicesrecut")
        self.assertEqual([x[2] for x in F["trials"][-5:]], [4, 35, 23, 24, 23])
        self.assertEqual(F["control"][0], 16)

    def test_training(self):
        D = past(65, "choicesblend")
        self.assertEqual(sorted(q[2] for q in D["plans"]), [1581, 1584, 1585, 1585])
        best = min(D["plans"], key=lambda q: q[2])
        self.assertEqual(max(x[0] for x in best[4][2:4] + best[4][8:10]), 570)

    def test_words(self):
        data = past(65, "choicesboth")
        self.assertEqual(data["hard"][1], [False, True])
        self.assertEqual(len(data["mate"]), 21)
        for c, d, h, table in data["mate"]:
            self.assertEqual(h, 6 + 2 * max(3 - c, 0) + 2 * (c == d == 0))
            self.assertFalse(any(x[-1] for x in table))
        self.assertFalse(
            any(t is None for tests in data["opposite"] for *_, t in tests)
        )
        init = past(65, "choicesends")
        self.assertTrue(all(t is None for t, q in init["lower"]))

    def test_priority(self):
        D = past(65, "choicespublic")
        self.assertEqual(D["direct"], [[2, 12, 3553], [3, 12, 2657], [4, 4, 1]])
        self.assertFalse(D["small"][2])
        self.assertTrue(min(D["residual"]) > 0)
        self.assertNotIn([[4], True], D["big"][-1])
        self.assertEqual(len(D["big"][0]), 24)
        self.assertFalse(any(q for q, r in D["tails"]))

        self.assertEqual(past(65, "choiceslive")["before"], [[0] * 24, [0] * 24])
        self.assertTrue(all(x > 0 for x, _ in past(65, "choiceslive")["after"]))

    def test_nonprivate(self):
        D = past(65, "choicesextend")
        self.assertEqual(
            [(t[1], t[5]) for t in D],
            [(226, True), (2280, False), (2688, True), (2304, True)],
        )
        extras = D[-1][-1]
        self.assertEqual(len({tuple(map(tuple, x)) for x in extras}), 24)
        for x in extras:
            I, J = map(set, zip(*x))
            self.assertTrue(all(i in J or i + 1 in J for i in range(5)))
            self.assertTrue(all(i in I or i + 1 in I for i in range(4)))
