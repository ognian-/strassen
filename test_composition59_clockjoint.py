from unittest import TestCase

from composition.fiftyeight.weightname import U, base, mirror
from composition.fiftynine.punctures import read
from composition.fortyseven.common import past


class Common(TestCase):
    def test_histories(self):
        D = past(59, "clockjoint")
        w = [0, 0, 0, 2, 4, 4, 1, 0]
        for i, j, rows in D["receipts"]:
            for h, z in rows:
                a, r = divmod(z, 240)
                b, g = divmod(r, 8)
                for t in range(1, 31):

                    def mark(q, n, s, stride, t=t):
                        v = [base()[n][mirror(30, s + t * stride * k)] for k in U]
                        weights = w[:]
                        if q:
                            weights[q - 1] = 0
                        return read(v, weights)

                    self.assertEqual(
                        bool(h >> (t - 1) & 1),
                        mark(i, 21, a, 1) != mark(j, 22, b, U[g]),
                    )

    def test_schedules(self):
        D = past(59, "clockjoint")
        self.assertEqual(len(D["zeros"]), 8)
        for key in ["point", "both"]:
            trial = D[key]
            h = trial["h"]
            broken = [
                sum((t - 1) % 30 + 1 not in row for t in trial["knot"])
                for row in D["zeros"]
            ]
            self.assertLess(min(broken), h)
            self.assertEqual(sorted(broken), sorted(trial["hidden"]))
