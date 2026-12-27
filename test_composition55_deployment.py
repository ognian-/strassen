"""Physical receipt integrity and independent prefix credit bounds."""

import json
import unittest
from itertools import product
from pathlib import Path

from composition.fiftyfive._deployment import display, exchange
from composition.fortyseven.common import past


def timing(panel, run):
    return json.loads(
        (
            Path(__file__).parent
            / "artifacts"
            / "campaign55_replay"
            / f"{panel}.{run}.json"
        ).read_bytes()
    )


class TestDeployments(unittest.TestCase):
    def test_plans(self):
        z = past(55, "quotes")
        profiles = past(55, "quotecredit")
        costs = [0] * 4
        totals = [0] * 4
        for (_, n, menu, rules), risk in zip(
            z["schedule"], profiles["risk"], strict=True
        ):

            def values(a, b, n=n):
                return [
                    0,
                    50 * n - 1 - a if a is not None else -(10**8),
                    50 * n - 1 - b,
                ]

            v = values(*menu)
            corners = [
                values(a, b)
                for a, b in product(
                    (1000, 12000) if menu[0] else (None,), (3000, 16000)
                )
            ]
            self.assertEqual(
                risk, min(max(max(x) - x[k] for x in corners) for k in range(3))
            )
            for j, (read, _, _, action, cap, state, loss) in enumerate(rules):
                self.assertEqual(loss, read * 100 + max(v) - v[action])
                self.assertLessEqual(loss, cap)
                costs[j] += 100 * read
                self.assertEqual(costs[j], state[-1])
                totals[j] += loss
        self.assertEqual(costs, [0, 300, 1200, 1100])
        self.assertEqual(totals, [25198, 14099, 1200, 1100])

    def test_robust_stop(self):
        z = past(55, "quotecredit")
        # A separate dynamic program keeps the smallest historical
        # prefix deficit for each accumulated saving and purchase count.
        for k, r in enumerate(z["budget"]):
            table = {(0, 0): 0}
            for cost, best in zip(z["risk"], r["known"], strict=True):
                out = {}
                for (u, s), previous in table.items():
                    for buy in range(1 + int(u < k)):
                        new = s + buy * (cost - 100)
                        out[u + buy, new] = min(
                            max(previous, best - new), out.get((u + buy, new), 10**8)
                        )
                table = out
                self.assertEqual(best, max(s for u, s in table))
            self.assertEqual(min(table.values()), r["arbitrary"][0])

    def test_price_ledger(self):
        fixed = past(55, "quotes")
        for run in ("a", "b"):
            data = timing("quotes", run)
            summary = display(data, fixed)
            self.assertEqual(len(summary["runs"]), 12)
            self.assertEqual(
                [x[1] for x in summary["policies"]], [25198, 14099, 1200, 1100]
            )
            data["workers"][2][1][-1][3][0][-1] += 1
            with self.assertRaises(AssertionError):
                display(data, fixed)

    def test_predecessor_ledger(self):
        fixed = past(55, "predecessors")
        for run in ("a", "b"):
            data = timing("predecessors", run)
            trial = exchange(data, fixed)
            self.assertEqual([len(s["jobs"]) for s in trial], [56, 56])
            data["runs"][1][-1][0][2][-1][3][0] = 0
            with self.assertRaises(ValueError):
                exchange(data, fixed)

    def test_revision(self):
        from composition.fiftyfive._deployment import async_prices

        z = past(55, "mailquotes")
        for run in ("a", "b"):
            t = timing("mailquotes", run)
            output = async_prices(t, z)
            self.assertEqual([x[1] for x in output["policies"]], [2397, 2500, 700, 600])
            self.assertTrue(all(x > 0 for x in output["overlap"]))
            t["overlap"][1][2] = t["overlap"][1][3]
            with self.assertRaises(AssertionError):
                async_prices(t, z)

    def test_expiry_timing(self):
        from composition.fiftyfive.quoteflags import tariff

        for n in range(1, 11):
            for k in range(n + 1):
                for p in range(16):
                    d = 13
                    w, v, _ = tariff(n, k, p, d)
                    self.assertEqual(w, min(n * d, n * p + k * d))
                    self.assertEqual(
                        v,
                        min(
                            [k * p] + [max(j * p, (n - j) * (d - p)) for j in range(k)]
                        ),
                    )
        records = past(55, "quoteflags")
        for p, w, v, *choices in records["ms"]:
            action = dict(zip(map(tuple, records["order"]), choices, strict=True))
            self.assertEqual(
                v, min(2 * p, max(p, 4 * (100 - p)), max(0, 5 * (100 - p)))
            )
            for flags in product(range(2), repeat=5):
                if sum(flags) > 2:
                    continue
                total = edits = 0
                for t, f in enumerate(flags):
                    a = action[t, edits]
                    total += p * a + 100 * (1 - a + a * f)
                    edits += f
                    self.assertLessEqual(
                        total, v + min((t + 1) * 100, (t + 1) * p + edits * 100)
                    )
