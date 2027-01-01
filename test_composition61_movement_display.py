"""Independent attainable pairs on the last date, with expiry and early stop."""

from itertools import product
from unittest import TestCase

from composition.sixtyone.movement_display import MS, models, read


def final_date(vector, mode):
    cap, *rest = map(int, vector.split())
    a, b = rest[8:10]
    buy, now, old, new, *v = rest[-28:]
    A, B = v[:12], v[12:]

    def pair(X, Y):
        return {(max(a, b), max(c, d)) for (a, c), (b, d) in product(X, Y)}

    def independent(menu, allow):
        if not allow:
            return menu
        return {(min(a for a, b in menu), min(b for a, b in menu))}

    answers = []
    for d in (24, 25, 26, 27, 99, 100):

        def heard(cost, paid, d=d):
            return (d == 99 and cost * MS != paid) or (
                d == 100 and cost != (paid + MS // 2) // MS
            )

        outcomes = set()
        for mask, pending in product(range(4), range(2)):
            paid = mask.bit_count() * 40 + buy * pending
            invoice = mask.bit_count() * 40 * MS + old * pending
            early = d <= 25 or bool(pending and heard(buy, old))

            def serve(
                quote,
                ask,
                actions=range(3),
                mask=mask,
                paid=paid,
                invoice=invoice,
                early=early,
                d=d,
            ):
                menu = set()
                for j in actions:
                    late = 70 if j and not j & mask else 0
                    fee = paid + ask * now + late
                    bill = invoice + ask * new + late * MS
                    if fee <= cap and bill <= 600 * MS:
                        menu.add(
                            (
                                fee * MS - b + A[3 * quote + j],
                                bill - b + B[3 * quote + j],
                            )
                        )
                return independent(menu, early or d <= 26 or (ask and heard(now, new)))

            valid = {(pending * paid * MS - a, pending * invoice - a)}
            for expired in [0, 1]:
                ask = int(expired or not pending)
                shown = pair(pair(serve(0, ask), serve(1, ask)), serve(2, ask))
                if ask:
                    shown = independent(shown | serve(3, 0), early)
                valid = pair(valid, shown)
            if mode:
                valid = pair(valid, serve(3, 0, [1] if mode == 2 else range(3)))
            outcomes.update(valid)
        outcomes = independent(outcomes, d == 24)
        if not answers:
            answers.extend(min(outcomes))
        answers.append(min(y for x, y in outcomes if x == answers[0]))
    return answers


class Display(TestCase):
    def test_terminal(self):
        for i, (_, vector) in enumerate(models()):
            for mode, row in enumerate(read("movement_display", 61)[i]["last"]):
                self.assertEqual(final_date(vector, mode), row[1:])

    def test_delays(self):
        for i, q in enumerate(read("movement_display", 61)):
            self.assertEqual(len(q["roots"]), 16)
            for name in ("prepaid", "commit"):
                h = q["roots"][name]
                d = h["deadline"]
                self.assertTrue(set(h["A"]).isdisjoint(h["B"]))
                self.assertEqual(h["loss"][d], 0)
                self.assertGreater(h["loss"][d + 1], 0)
                self.assertEqual(h["loss"][-1] + h["opt"][1], h["solvent"][2])
                self.assertEqual(
                    h["solvent"],
                    read(f"movement_display{i}", 60)["roots"][name]["solvent"],
                )
