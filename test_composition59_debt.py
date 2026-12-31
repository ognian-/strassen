"""Independent observation, price and payment checks on word 538."""

import json
import unittest
from collections import Counter
from itertools import chain

from composition.campaign59 import ARCHIVE
from composition.fiftynine import dates, loops, repay


def read(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


def tagged(rows, j, l):
    for i, words in rows.items():
        for w in words:
            row = loops.ledger(w)
            if i == j and l in row:
                row[631] = row[l]
            yield row


class Addresses(unittest.TestCase):
    def test_components(self):
        src = read("loops")
        small, large, no, any_ = src["graphs"]
        self.assertEqual([small["vertices"], large["vertices"]], [33787, 844130])
        for item, expected in [
            (small, [3, 1, 161, 129, 111, 0, 2, 4]),
            (large, [3, 1, 174, 142, 178, 0, 2, 4]),
            (no, [26, 98, 15]),
            (any_, [33, 110, 15]),
        ]:
            self.assertEqual([q["ranks"][0] for q in item["components"]], expected)
            for x in item["components"]:
                self.assertEqual(x["cycles"], 1 + x["edges"] // 2 - x["vertices"])
                self.assertEqual(len(x["extra"]), x["ranks"][0] - x["ranks"][1])
                self.assertTrue(all(i > 310 for i in x["extra"]))
        self.assertEqual(
            sorted(chain.from_iterable(r["slots"] for r in small["components"])),
            list(range(1, 130)),
        )

    def test_tag_changes_rank_only_when_joint(self):
        # Appending a tagged copy of a linear reading on just one slot
        # increases the rank iff it is nonzero on the joint kernel.
        all_words = dates.available(ARCHIVE)
        small = {j: [w for w in all_words[j] if len(w) <= 24] for j in dates.BIG}

        def visible(p, j, i):
            piv, _ = loops.pivots(tagged(p, j, i), lambda k: True)
            return 631 in piv

        for anchor, i, bank in [(30, 591, small), (118, 223, all_words)]:
            for j in bank:
                if anchor != j:
                    self.assertFalse(
                        visible({k: bank[k] for k in (anchor, j)}, anchor, i)
                    )
            self.assertTrue(visible(bank, anchor, i))
        self.assertIn(591, read("dates")["l24"])

    def test_dates(self):
        d = read("dates")
        self.assertEqual([v[0] for v in d["big"] if v[3]], [24, *range(68, 84, 2)])
        cat = {r[0]: r[1:] for r in d["calendar"]}
        self.assertEqual(cat[24], [20, 20, 0, 12, 0])
        self.assertEqual(cat[82][:3], [109, 48, 61])
        self.assertEqual(cat[84][:3], [113, 47, 66])
        self.assertEqual(d["calendar"][-1][1:], [147, 48, 99, 110, 53])
        for l, r, k, g, miss, p in d["big"]:
            self.assertEqual(g, miss)
            self.assertEqual(sum(p) - k + g, cat[l][-1])
        self.assertEqual(
            [r[0] for r in d["cuts"]["all"]["missing"]], [[30, 44, 118], [30, 76, 118]]
        )

    def test_closed(self):
        d = json.loads(repay.DATA.read_text())
        self.assertEqual(read("repay")["active"], [44, 12, 182])
        self.assertEqual([read("repay")[q] for q in ("cheap", "tight")], [484, 230])
        self.assertEqual(read("repay")["tree"]["actions"], 452)
        for h, rows in d["batch"]:
            v = Counter()
            mark = length = p = 0
            for n, j, w in rows:
                self.assertLessEqual(len(w), 24)
                x = loops.ledger(w)
                v.update({i: n * a for i, a in x.items()})
                length += n * len(w)
                m = x.get(591, 0) if j == 30 else 0
                mark += n * m
                p += n * ((x.get(586, 0) + m) % 2)
            self.assertFalse(+v or -v)
            self.assertEqual(mark, h)
            self.assertEqual(p % 2, h % 2)
            self.assertEqual(length, [0, 352, 682, 1032, 1362, 1712, 2042][h])
            for q in range(60):
                for sign in (-1, 1):
                    self.assertEqual(repay.floor(sign * (h + 6 * q)), length + 2042 * q)

    def test_edge_prices(self):
        d = json.loads(repay.DATA.read_text())
        prices = dict(d["prices"])
        x = read("loops")
        for j, flat in x["fronts"]:
            stream = iter(map(int, flat.split()))
            for u, v, e, distance in zip(stream, stream, stream, stream, strict=True):
                self.assertLessEqual(distance, 12)
                a, b = repay.charge(j, e, prices)
                c, t = repay.charge(j, -e, prices)
                self.assertEqual((a, b + t), (c, 6))
            for n, place, w in chain(d["tree"], *(r for h, r in d["batch"])):
                if place != j:
                    continue
                q = sum(repay.charge(j, e, prices)[1] for e in w)
                self.assertGreaterEqual(q, 0)
