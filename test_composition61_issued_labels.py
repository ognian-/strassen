"""Independent short checks on decisions, obligations, weights and two-loss caps."""

import json
from pathlib import Path
from unittest import TestCase

BASE = Path(__file__).parent / "artifacts"


def read(name):
    return json.loads((BASE / "campaign61" / f"issued_{name}.json").read_text())


class Acquisition(TestCase):
    def test_bill(self):
        old = json.loads((BASE / "campaign60/upgrade.json").read_text())
        for name, x in read("stock").items():
            served = old[name]["reserve"]["served_masks"]
            self.assertEqual(len(x["boundaries"]), 42)
            self.assertEqual(
                max(
                    v["advance"]
                    for v in x["boundaries"].values()
                    if v["editable"][0] == x["late"]
                ),
                216,
            )

            def legal(i, m, served=served):
                return (served[m] >> i) & 1

            groups = [int(legal(i, x["flags"][1])) for i in range(72)]
            for key, v in x["boundaries"].items():
                sizes = list(map(int, key.split(",")))
                self.assertEqual(v["advance"], sum(sizes[g] for g in groups))
                price, edits, code, Y, P = v["editable"]
                self.assertEqual([p.bit_count() for p in P], sizes)
                self.assertEqual({*Y[0], *Y[1]}, {*code[0], *code[1]})
                actual = w = 0
                for i, g in enumerate(groups):
                    cost, edited = min(
                        (m.bit_count(), m not in code[g])
                        for m in Y[g]
                        if legal(i, m) and (m & P[g]) == P[g]
                    )
                    actual += cost
                    w += edited
                self.assertEqual((actual, w), (price, edits))
                for k, (p, A, Q) in v["remembered"].items():
                    self.assertLessEqual(max(map(len, A)), int(k))
                    self.assertEqual([q.bit_count() for q in Q], sizes)
                    seen = sum(
                        min(
                            m.bit_count()
                            for m in A[g]
                            if legal(i, m) and (m & Q[g]) == Q[g]
                        )
                        for i, g in enumerate(groups)
                    )
                    self.assertEqual(p, seen)

    def test_announcements(self):
        old = json.loads((BASE / "campaign60/upgrade.json").read_text())
        for name, p in read("signals").items():
            served = old[name]["reserve"]["served_masks"]
            late = p["masks"]
            self.assertEqual(sum(m.bit_count() for m in late), p["late"])
            for i in p["core"]:
                best = [
                    m
                    for m, x in enumerate(served)
                    if (x >> i) & 1 and m.bit_count() <= late[i].bit_count()
                ]
                self.assertEqual(best, [late[i]])
            q = p["prices"]
            self.assertEqual(q["hidden-5"][0], q["erased-5"][0])
            self.assertGreater(q["hidden-5"][0], q["first-5"][0])
            self.assertEqual(q["first-5"][0], 1 + q["erased-6"][0])
            for hint, (cost, m, t) in q.items():
                self.assertEqual(cost, 432 - (6 - m.bit_count()) * len(t))
                k, d = hint.split("-")
                e = p["exceptions"]
                for i in {
                    "first": [e[0]],
                    "second": [e[1]],
                    "erased": [None],
                    "hidden": e,
                }[k]:
                    for H in [p["core"], *p["other"]]:
                        for early in (0, 1):
                            offers = {
                                late[j] for j in H if j != i and (j in t) == early
                            }
                            self.assertLessEqual(len(offers), int(d))
        self.assertEqual(len(read("damage")["retained"]), 10)

    def test_height(self):
        old = json.loads((BASE / "campaign60/upgrade.json").read_text())
        peak = read("peak")
        for panel, T in peak["by_address"].items():
            served = old[panel]["reserve"]["served_masks"]
            self.assertEqual(
                {int(m) for m in T}, {m for m, b in enumerate(served) if b}
            )
            for m, prices in T.items():
                self.assertEqual(sum(1 << int(i) for i in prices), served[int(m)])
                for part in (0, 1):
                    height, i, j, t, r = peak["maxima"][f"{panel}-{m}-{part}"]
                    self.assertEqual(prices[str(i)][part], [height, j, t])
                    self.assertEqual(height, max(x[part][0] for x in prices.values()))
                    self.assertEqual(height, max(map(abs, r)))
                    self.assertEqual((r[i], r[j], j >= 72), (0, 0, bool(part)))
            a = read("caps")[panel]
            floor = max(p[0] for costs in T["63"].values() for p in costs)
            self.assertEqual(a["absolute_height"], floor)
            for k, offers in a["cap_absolute"].items():
                for kind, (p, h, _, _) in offers.items():
                    self.assertLessEqual(h, floor)
                    self.assertGreaterEqual(p, a["no_cap"][k][kind][0])

    def test_seats(self):
        from composition.sixty.seatcode import Board

        b = Board()
        game = read("seats")
        for name, table in game["models"].items():
            self.assertEqual(sum(table["weights"]), 2048 if name == "published" else 16)
            for k, d, w, c, proof in table["frontier"]:
                self.assertEqual(len({tuple(z) for z in proof["codes"]}), 16)
                self.assertTrue(
                    all(0 <= x < k and 0 <= y < d for x, y in proof["codes"])
                )
                self.assertEqual(sum(proof["groups"]), 65535)
                paid = edits = 0
                for i, (x, _) in enumerate(proof["codes"]):
                    (g,) = [s for s, V in enumerate(proof["groups"]) if V >> i & 1]
                    edits += g != x
                    paid += table["weights"][i] * sum(
                        1
                        for j in b.index
                        if j >= 0 and not proof["first"][g][j] & table["seat"][i][j]
                    )
                self.assertEqual((paid, edits), (c, w))
        flex = read("flex")
        self.assertEqual(flex["direct"]["paid"], {"0": 1})
        self.assertEqual(flex["edit"]["changed"], [12])
        self.assertIsNone(flex["relaxed_solution"])
        self.assertEqual(read("removals")["lower"][0][0], 8)
        self.assertEqual(read("private")["lower"][0], 16)
