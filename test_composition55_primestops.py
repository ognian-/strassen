"""Brute-force two positions and interruption dates on a separate small alphabet."""

import json
from itertools import accumulate, combinations, product
from pathlib import Path
from unittest import TestCase

from composition.fiftyfive.primestops import adapt, cut_bill, hold
from composition.liv_pilot.chronology import replay


def data():
    archive = Path(__file__).parent / "artifacts"
    return json.loads((archive / "campaign55/primestops.json").read_text())


class Stops(TestCase):
    def test_static(self):
        for charges in product((1, 3), repeat=6):
            P = list(accumulate(charges, initial=0))
            for h in range(2, 7):
                for k in range(7):
                    R = [P[i] - P[k if i >= k else 0] for i in range(h)]
                    for d in (1, 2):
                        scores = [sum(z) for z in combinations(R, d)]
                        v, c, dates = hold(P, h, k, d)
                        self.assertEqual(
                            (v, c), (max(scores), scores.count(max(scores)))
                        )
                        self.assertEqual(v, sum(R[i] for i in dates))
                    pair = [
                        (P[i] + P[j], R[i] + R[j], P[h] - P[i])
                        for i, j in combinations(range(h), 2)
                    ]
                    self.assertEqual(
                        cut_bill({"tests": P}, 0, h, k), list(map(sum, zip(*pair)))
                    )
                    if k:
                        a, b = (
                            hold(P, h, k, 2)[0],
                            P[h - 1] - charges[k - 1] if k < h else 0,
                        )
                        self.assertGreaterEqual(a, b)

    def test_rewrite(self):
        for charges in product((1, 4, 9), repeat=5):
            P = list(accumulate(charges, initial=0))
            h = 5
            for k in range(h):
                outer = []
                for i in range(h - 1):
                    old = k if k <= i else 0
                    strategies = []
                    for t in range(i, h):
                        strategies.append(
                            max(P[j] - P[t if t <= j else old] for j in range(i + 1, h))
                        )
                    outer.append(P[i] - P[old] + min(strategies))
                self.assertEqual(adapt(P, h, k), max(outer))

    def test_responses(self):
        report = data()
        _, _, rules, A = replay(24576)
        for group, off, stop in zip(
            report["headers"], (0, 8192), (8192, 24576), strict=True
        ):
            rows = dict(group["nonempty"])
            for i in range(off, stop, 128):
                code = rows.get(i, 0)
                recovered = [0] * 128
                while code:
                    code, z = divmod(code, 2**13)
                    t, v = divmod(z, 32)
                    recovered[t - 1] = v
                self.assertEqual(tuple(recovered), A[i : i + 128])
        for plan in report["schedules"]:
            if plan["h"] == 64 and plan["losses"] == 2:
                self.assertEqual(plan["frozen"], 33)
                self.assertGreater(plan["test"][2][0], plan["test"][1][0])
        self.assertEqual(rules[2], 5)
