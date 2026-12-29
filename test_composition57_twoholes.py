from collections import Counter
from itertools import combinations, product
from unittest import TestCase

from composition.fiftyseven._erasure import labels, normal, quoted
from composition.fortyseven.common import past


def legal4(a):
    s = 1 << a
    return {
        (
            (w + x + y + z + 4 // s * j) % 4,
            (w - x + y - z) % 4,
            (w - y) % 4,
            (x - z) % 4,
        )
        for w, x, y, z, j in product(range(4), range(4), range(4), range(4), range(s))
    }


class Repairs(TestCase):
    def test_exact(self):
        D = past(57, "damaged")
        for a in range(3):
            legal = legal4(a)
            R = next(r for r in D if r["case"] == [2, 2, a, 2])
            for k in (0, 1):
                H = Counter()
                for w in legal:
                    H.update(
                        {
                            tuple(0 if t in (i, j) else x for t, x in enumerate(w))
                            for i, j in combinations(range(4), 2)
                            if not k or w[i] and w[j]
                        }
                    )
                self.assertEqual(Counter(H.values()), Counter(dict(R["hidden"][k])))
                if not a:
                    self.assertEqual(H[2, 0, 0, 0], 7 - k)
                    self.assertEqual(H[0, 0, 0, 0], 5 - 3 * k)
        self.assertEqual(len(D), 18)
        S = next(r for r in D if r["case"] == [2, 3, 0, 3])
        self.assertEqual(S["earliest"][0][-1], [3, 17374])
        self.assertEqual(S["hidden"][0][-1], [95, 1])
        self.assertEqual(S["hidden"][1][-1], [80, 1])

    def test_charts(self):
        D = past(57, "twoholes")
        for V in D["small"]:
            if V[0][:2] != [2, 2]:
                self.assertGreater(V[3][1], V[4][0])
        for r in D["groups"]:
            p, h, a = r["chart"]
            if a:
                self.assertEqual(r["survives"], 0)
            elif p == 2:
                m = p**h - 2
                self.assertEqual(r["survives"], m * (m - 1) // 2 - 1)
            else:
                m = p**h - p
                self.assertEqual(r["survives"], m * (m - 1) // 2)
        B = labels(3, 2)
        _, fees, _ = quoted(3, 2, 0)
        Q = {(B[x], B[y]): k for x, y, k, v in fees}
        self.assertEqual(Q[(2, 0), (2, 3)], 27)
        self.assertEqual(Q[(2, 0), (2, 1)], 9)
        self.assertEqual(quoted(2, 5, 0)[-1], [46347, 46036])

    def test_detection(self):
        for r in past(57, "holearrows"):
            p, h, a = r["case"]
            if p**h > 9:
                continue
            n = p**h
            m, A = normal(p, h, a, h)
            for (i, j), all_values, positive in r["dates"]:
                C = [Counter(), Counter()]
                for x, y in product(range(n), repeat=2):
                    if (p, j) == (2, 1) and a < h and (x - y) % 2:
                        continue
                    V = [
                        (x * b + y * c) % d
                        for b, c, d in zip(A[i], A[j], m, strict=True)
                    ]
                    t = next(
                        (k for k in range(h) if any(v % p ** (k + 1) for v in V)), h
                    )
                    C[0][t] += 1
                    if x * y:
                        C[1][t] += 1
                self.assertEqual(
                    [[w[k] for k in range(h + 1)] for w in C], [all_values, positive]
                )
