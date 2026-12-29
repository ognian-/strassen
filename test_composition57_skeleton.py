from functools import lru_cache
from unittest import TestCase

from composition.fiftyseven import skeleton as s
from composition.fortyseven.common import past


def determinant(A):
    # Alternate expansion by the first available row, independent of the
    # chord transform. Columns can carry several signed incidences.
    @lru_cache(None)
    def recurse(mask):
        if not mask:
            return 1
        row = A[len(A) - mask.bit_count()]
        return sum(
            (-1) ** ((mask & ((1 << j) - 1)).bit_count()) * a * recurse(mask ^ (1 << j))
            for j, a in enumerate(row)
            if a and mask >> j & 1
        )

    return recurse((1 << len(A)) - 1)


class Calibration(TestCase):
    def test_spectra(self):
        result = past(57, "skeleton")
        self.assertEqual(
            [r["cores"] for r in result["levels"]], [1, 2, 18, 195, 2579, 365, 2602]
        )
        self.assertEqual(result["levels"][-1]["signings"], 1143048192)
        for t in result["levels"]:
            for d, _, C, S, count, f in t["witnesses"]:
                E = list(zip(f[::2], f[1::2], strict=True))
                A = s.matrix(E, C, S)
                self.assertEqual(abs(determinant(A)), d)
                self.assertGreaterEqual(count, d)
                self.assertIn(C, s.colourings(t["cycles"]))
        full = result["all"]
        for k, r in [(6, 29), (7, 53), (8, 89)]:
            self.assertNotIn(r, full[k])
        for k, r in [(6, 27), (7, 45), (8, 75)]:
            self.assertIn(r, full[k])
            self.assertNotIn(r, [v[0] for v in result["levels"][k - 2]["witnesses"]])

    def test_primes(self):
        cases = past(57, "skeleton")
        for p, b, w, positive, signed in cases["atoms"]:
            self.assertEqual(b, signed)
            if b is None:
                self.assertFalse(any(d % p == 0 for d in cases["all"][-1]))
                continue
            self.assertFalse(any(d % p == 0 for d in cases["all"][b - 1]))
            _, _, C, S, _, f = next(
                q for q in cases["levels"][b - 2]["witnesses"] if q[0] == p
            )
            A = s.matrix(list(zip(f[::2], f[1::2], strict=True)), C, S)
            self.assertTrue(any(w))
            self.assertEqual(
                [sum(a * b for a, b in zip(row, w, strict=True)) % p for row in A],
                [0] * len(A),
            )
            if positive is not None:
                self.assertGreaterEqual(positive, b)

    def test_straight(self):
        for run in past(57, "chains"):
            for p, u, v in run["values"]:
                self.assertEqual(u, v)
                if not u:
                    continue
                self.assertEqual((u[0], u[-1]), (1, p))
                for i, z in enumerate(u[1:], 1):
                    self.assertTrue(
                        any(
                            a + b == z or (run["signed"] and abs(a - b) == z)
                            for a in u[:i]
                            for b in u[:i]
                        )
                    )
