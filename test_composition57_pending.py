"""Independent byte and cut checks of the pending revision certificates."""

import json
import unittest
from fractions import Fraction
from pathlib import Path

from composition.fiftyfour import _lagproof as liv
from composition.fiftyseven import pending
from composition.liv_pilot.frames import START, VALUES, G, L, change

ROOT = Path(__file__).parent / "artifacts"
CASES = [
    ("line", L, False),
    ("line_mixed", L, True),
    ("square", G, False),
    ("square_mixed", G, True),
]


def opt(mode, mixed, data, start=START):
    v = [{start: 0}] + [{} for _ in data]
    for i, d in enumerate(v):
        for w in liv.WIDTHS[mixed]:
            if i + w > len(data):
                continue
            for state, bill in d.items():
                for cost, _, out in liv.edges(
                    mode, mixed, tuple(data[i : i + w]), state
                ):
                    dest = v[i + w]
                    dest[out] = min(dest.get(out, 10**9), bill + cost)
    return min(v[-1].values())


def lock(bits, phase):
    end = 8 * ((phase + len(bits)) // 8)
    return bits[: max(0, end - phase)]


def reverse_bill(mode, mixed, data, offset, reply):
    # Terminal potential −6 times the byte overrun.  Only the fork position
    # is restricted, and only on the unprotected branch.
    n = len(data) - 3
    states = liv.states(mode)
    v = [{} for _ in range(n)] + [{s: -6 * d for s in states} for d in range(4)]
    for i in reversed(range(n)):
        for s in states:
            opts = []
            for w in liv.WIDTHS[mixed]:
                if reply is not None and i <= offset < i + w and w != 1:
                    continue
                for cost, j, t in liv.edges(mode, mixed, tuple(data[i : i + w]), s):
                    if i == offset and reply is not None and j != reply:
                        continue
                    opts.append(cost + v[i + w][t])
            v[i][s] = min(opts)
    return [min(v[i].values()) + 6 * i for i in range(max(liv.WIDTHS[mixed]))]


class Pending(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.receipt = json.loads((ROOT / "campaign57" / "pending.json").read_text())
        cls.old = json.loads((ROOT / "campaign56" / "ticking.json").read_text())

    def test_paid_suffix_and_reset(self):
        for name, m, mixed in CASES:
            p = self.receipt[name]
            h = p["approach"]
            data = [x for x, _ in h["prefix"]]
            labels = [(1, k) for _, k in h["prefix"]]
            before, after = [
                liv.emit(m, mixed, tuple(data + [2]), labels + [(1, k)]) for k in (2, 1)
            ]
            self.assertEqual(h["before"], before[0])
            self.assertEqual(h["after"], after[0])
            self.assertEqual(len(before[0]) - len(after[0]), 5)
            self.assertTrue(after[0].startswith(lock(before[0], 0)))
            costs = [opt(m, mixed, h["tail"], s) for _, s in [before, after]]
            self.assertEqual(h["prices"], costs)
            self.assertEqual(costs[0] - costs[1] + 5, 10 if m == L else 11)
            for u, v, prices, d in p["reset"]:
                self.assertEqual(prices, [opt(m, mixed, w) for w in (u + v, u, v)])
                self.assertEqual(d, prices[0] - sum(prices[1:]))
            self.assertEqual(p["reset"][-1][-1], 6)
        self.assertEqual(self.receipt["square_mixed"]["reset"][0][-1], 5)

    def test_continuous_pair_lower(self):
        for name, m, mixed in CASES:
            rows = self.receipt[name]["continuous"]
            self.assertEqual(
                {(r, p) for r, p, _, _ in rows},
                {(r, p) for r in range(8) for p in (0, 2)},
            )
            for r, p, x, reply in rows:
                self.assertEqual(len(reply), 10)
                words = [liv.word(2, mixed, (x,), j) for j in range(10)]
                for j, y in enumerate(reply):
                    base = opt(m, mixed, [x, y])
                    for k, u in enumerate(words):
                        if not u.startswith(lock(words[j], r)):
                            continue
                        q = change(m, START, k)[1]
                        for t in range(10):
                            cost = len(u) + len(liv.word(q, mixed, (y,), t))
                            for fee in (p, 2 + p // 2):
                                z = (m == G and not mixed) * min(1, 3 - fee)
                                loss = (
                                    cost
                                    - base
                                    + fee * (j != k)
                                    + z * (int(r >= 6) - int((r + cost) % 8 >= 6))
                                )
                                self.assertGreaterEqual(loss, 9 if mixed else 3)
            old = self.old[name.split("_")[0]]["prices"]
            self.assertEqual(old["mixed"][0], 9)
            self.assertEqual(
                old["worst"],
                [[3] * 4] * 6 + ([[2, 2, 2, 3]] if m == G else [[3] * 4]) * 2,
            )

    def test_two_tariffs(self):
        q = pending.pair_value
        self.assertEqual(q(5, 1, 0, 5), 12)
        self.assertEqual(q(5, 5, 0, 1, continuous=True), 14)
        self.assertEqual(q(5, 1, Fraction(5, 2), 1, continuous=True), Fraction(29, 2))
        self.assertEqual(q(5, 5, 0, 1, continuous=True, mixed=True), 45)
        self.assertEqual(q(5, 0, 0, 1, continuous=True), 15)
        self.assertEqual(pending.block_value(5, 2, Fraction(1, 2), G), 7)
        self.assertEqual(pending.block_value(5, 2, 10, L), 15)
        with self.assertRaises(ValueError):
            q(2, 1, 0, 2, continuous=True)
        with self.assertRaises(ValueError):
            pending.block_value(3, -1, 0, G)

    def test_protected_and_unprotected(self):
        for name, m, mixed in CASES:
            b = self.receipt[name]["blocks"]
            u, x = b["predicted"], b["fork"]
            pre = [(1, VALUES.index(y) + 1) for y in u]
            old = liv.emit(m, mixed, tuple(u + [x]), pre + [(1, b["provisional"])])[0]
            self.assertEqual(b["old"], old)
            self.assertEqual(len(b["reply"]), 10)
            for row in b["samples"]:
                y = row["y"]
                source = u + [x, y] + b["tail"]
                for key in ["optimal", "retain"]:
                    seq = pre + [(1, j) for j in row[key]]
                    bits, state = liv.emit(m, mixed, tuple(source), seq)
                    self.assertEqual(state, START)
                    self.assertTrue(bits.startswith(lock(old, 0)))
                    self.assertEqual(
                        len(bits) - b["bill"], 0 if key == "optimal" else row["excess"]
                    )
                self.assertEqual(b["bill"] % 8, 0)
                self.assertLessEqual(row["excess"], b["gain"])
                for a in [None, *(j for j, t in enumerate(b["reply"]) if t == y)]:
                    k = 0 if a is None else a + 1
                    costs = reverse_bill(m, mixed, source + u[:3], len(u), a)
                    expected = [
                        min(z - 6 * d for d, z in enumerate(v)) + 6 * r
                        for r, v in enumerate(row["rows"][k])
                    ]
                    self.assertEqual(costs, expected)
                    self.assertGreaterEqual(
                        min(costs), b["bill"] + (a is not None) * b["gain"]
                    )

    def test_authentic_disclosure_dates(self):
        for name, m, mixed in [*CASES, ("pilot", G, False)]:
            if name == "pilot":
                d = self.receipt[name]
                head, x, ends = (2,), 23, ((2, 7, 7), (17, 2, 7))
            else:
                d = self.receipt[name]["delayed"]
                head, x, ends = liv.head(m), 255, liv.ENDS[m]
            w = min(d["heads"], key=len)
            self.assertEqual(len(w), opt(m, mixed, head))
            self.assertEqual(
                d["gain_phases"],
                [
                    r
                    for r in range(8)
                    if all(b.startswith(lock(w, r)) for b in d["heads"])
                ],
            )
            self.assertLess(d["common"], min(d["early"][1]) - 7)
            k = d["unknown"]
            for end, base in zip(ends, d["costs"], strict=True):
                for i in range(3):
                    self.assertEqual(
                        opt(m, mixed, head + (x,) * (k + 4 * i) + end),
                        base + i * (24 if x == 23 else (35 if mixed else 36)),
                    )
            self.assertEqual(sorted(d["excess"]), [0, 1])
