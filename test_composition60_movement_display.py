"""Enumerate the complete signed final step separately from the native solver."""

from itertools import product
from unittest import TestCase

from composition.sixty.movement_display import MS, models, read


def last(vector, mode):
    cap, *rest = map(int, vector.split())
    a, b = rest[8:10]
    buy, now, old, new, *v = rest[-28:]
    A, B = v[:12], v[12:]

    def both(x, y):
        return {
            (max(a, b), max(c, d), max(e, f)) for (a, c, e), (b, d, f) in product(x, y)
        }

    outcomes = set()
    for mask, pending in product(range(4), range(2)):
        paid = mask.bit_count() * 40 + buy * pending
        invoice = mask.bit_count() * 40 * MS + old * pending
        if paid > cap:
            continue

        def serve(quote, ask, actions=range(3), mask=mask, paid=paid, invoice=invoice):
            T = set()
            for j in actions:
                late = 70 if j and not j & mask else 0
                fee = paid + ask * now + late
                if fee <= cap:
                    bill = invoice + ask * new + late * MS
                    T.add(
                        (
                            fee * MS - b + A[3 * quote + j],
                            bill,
                            bill - b + B[3 * quote + j],
                        )
                    )
            return T

        stop = {(pending * paid * MS - a, pending * invoice, pending * invoice - a)}
        valid = stop
        for expired in [0, 1]:
            ask = int(expired or not pending)
            shown = both(both(serve(0, ask), serve(1, ask)), serve(2, ask))
            valid = both(valid, shown | serve(3, 0) if ask else shown)
        if mode:
            choices = serve(3, 0, [1] if mode == 2 else range(3))
            valid = both(valid, choices)
        outcomes.update(valid)
    best = min(x[0] for x in outcomes)
    return [
        best,
        *[
            f(x[i] for x in outcomes if x[0] == best)
            for i in [1, 2]
            for f in [min, max]
        ],
    ]


class Display(TestCase):
    def test_terminal(self):
        for i, (_, vector) in enumerate(models()):
            for mode, row in enumerate(read(f"movement_display{i}", 60)["last"]):
                self.assertEqual(last(vector, mode), [row[0], *row[5:]])

    def test_slack(self):
        for i, q in enumerate(read("paidguards", 59)["display"]):
            R = read(f"movement_display{i}", 60)["roots"]
            for j, key in enumerate(["intact", "before", "prepaid", "commit"]):
                row = R[key]
                fit, bill, loss = q[3][j]
                self.assertEqual(row["fit"], fit)
                self.assertGreaterEqual(bill, row["local"][0])
                self.assertLessEqual(loss, row["local"][-1])
                target, upper, lower = row["common"]
                self.assertTrue(upper <= target <= lower)
                self.assertGreater(target, 5201 * MS)
            self.assertEqual([R[f"date{j}"]["fit"] for j in range(9)], q[4])
            for k in ["fit", "solvent", "common", "all", "no_reserve"]:
                self.assertEqual(R["commit"][k], R["prepaid"][k])
            self.assertNotEqual(R["commit"]["local"], R["prepaid"]["local"])
            if i == 1:
                self.assertEqual(
                    R["commit"]["no_reserve"] - R["commit"]["fit"], 868652202
                )
