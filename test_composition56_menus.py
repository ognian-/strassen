"""Small full-information adversaries independent of the cached policy tables."""

import unittest
from itertools import product

from composition.fiftysix import menugame as d
from composition.fortyseven.common import past


def reference(h, credit, mode, protect=None):
    def stage(i, b, left):
        if i == h:
            return -protect[i] if protect else 0
        risks = []
        for lease, build, pend in product((False, True), repeat=3):
            if (i == 0 or mode == "immediate") and pend:
                continue
            if (lease or build) and mode == "late":
                continue
            allowed = (True, lease, build)
            buy = 40 * (lease + build) + 35 * pend
            if buy > b:
                continue
            failures = [(buy if pend else 0) - protect[i]] if protect and i else []
            for expired in range(1 + int(i > 0 and left > 0)):
                values = []
                for ask in (0, 1):
                    price = buy + ask * 100
                    if price > b:
                        continue
                    public = ask or (pend and not expired)
                    losses = []
                    for fee in d.alternatives(i):
                        outcomes = []
                        for a in range(3):
                            activation = 0 if allowed[a] else 70
                            if price + activation > b or (
                                activation and mode == "early"
                            ):
                                outcomes.append(float("inf"))
                                continue
                            total = price + activation
                            bad = max(
                                max(0, *[p - q for q in fee])
                                - (0 if not a else p - fee[a - 1])
                                for p in (45 * d.CALLS[i] - 1, 55 * d.CALLS[i] - 1)
                            )
                            outcomes.append(
                                total + bad + stage(i + 1, b - total, left - expired)
                            )
                        losses.append(outcomes)
                    values.append(
                        max(map(min, losses))
                        if public
                        else min(map(max, zip(*losses, strict=True)))
                    )
                failures.append(min(values))
            risks.append(max(failures))
        return min(risks)

    return stage(0, credit, 2)


class PaidDisplay(unittest.TestCase):
    def test_short(self):
        for mode, stop in product(
            ("early", "late", "joint", "immediate"), (None, (0, 355, 815))
        ):
            state, _, clear = d.game(mode, 2, stop)
            for budget in (120, 175, 280):
                self.assertEqual(state(budget)[0], reference(2, budget, mode, stop))
            clear()

    def test_counts(self):
        # A fixed deferral policy admits every choice of up to two flags.
        count, _, clear = d.game("defer", 9)
        worst, n = count(0)
        self.assertEqual(n, 1 + 8 + 28)
        self.assertEqual(
            worst,
            sum(
                max(55 * m - 1 - min(q) for q in d.alternatives(i))
                for i, m in enumerate(d.CALLS)
            ),
        )
        clear()
        z = past(56, "menugame")
        self.assertEqual(z["previous"][0], 5201)
        self.assertEqual(z["modes"]["defer"][0][6], 129)

    def test_obligations(self):
        M = past(56, "menugame")["modes"]
        for mode, rows in M.items():
            for initial, cum, w, n, terminal, excess, ties, arbitrary in rows:
                self.assertGreater(min(n, ties), 0)
                for trial in (terminal, arbitrary):
                    prefix = 0
                    reserve = initial
                    for i, (mask, x, y, r, a, fee, net, rem) in enumerate(trial):
                        self.assertTrue(not x or i)
                        self.assertFalse(x and i not in d.CHANGES and y)
                        self.assertEqual(r, bool(a and not (mask & a)))
                        if mode == "early":
                            self.assertFalse(r)
                        if mode == "late":
                            self.assertFalse(mask)
                        self.assertEqual(
                            fee, mask.bit_count() * 40 + 35 * x + 100 * y + 70 * r
                        )
                        reserve -= fee
                        self.assertEqual(reserve, rem)
                        self.assertGreaterEqual(rem, 0)
                        if i and trial is arbitrary:
                            self.assertLessEqual(
                                prefix + (35 + mask.bit_count() * 40 if x else 0),
                                cum[i] + excess,
                            )
                        prefix += net
                    self.assertLessEqual(
                        prefix, w + (excess if trial is arbitrary else 0)
                    )
        self.assertEqual(
            [M[s][1][2] for s in ("early", "late", "joint")], [12717, 12687, 11462]
        )
