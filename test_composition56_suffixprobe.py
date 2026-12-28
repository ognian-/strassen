"""Reproduce the native suffix counts independently with Python integers."""

import json
import unittest
from functools import cache
from itertools import accumulate
from math import comb
from pathlib import Path

from composition.fiftysix import _countplanes as base
from composition.fiftysix import suffixprobe as p


def check(m, planes):
    rows = [tuple(comb(i, j) for j in base.ROWS) for i in range(m + 1)]
    count = [0, 0, 0]

    @cache
    def cases(i):
        shifts, *values = base.vectors(i, planes)
        scaled = [
            tuple(v >> j for v, j in zip(r, shifts, strict=True))
            for r in rows[1 : i + 1]
        ]
        proof = []
        for c in values:
            s = [sum(a * b for a, b in zip(w, c, strict=True)) for w in scaled]
            turns = []
            for g in (s[1::2], s[::2]):
                top = list(accumulate(sorted(g * 2, reverse=True), initial=-sum(g)))
                turns.append([top[k] for k in range(len(top))])
            proof.append((c, turns))
        return shifts, proof

    def walk(i, T, x, y):
        count[0] += 1
        if abs(x) > i // 2 or abs(y) > (i + 1) // 2:
            return
        if any(abs(w) > comb(i + 1, j + 1) for w, j in zip(T, base.ROWS, strict=True)):
            return
        if i < 89:
            raise AssertionError
        count[1] += 1
        shifts, proof = cases(i)
        D = [v >> b for v, b in zip(T, shifts, strict=True)]
        for c, (E, O) in proof:
            z = sum(a * b for a, b in zip(D, c, strict=True))
            for sign in (-1, 1):
                if z * sign > E[i // 2 + x * sign] + O[(i + 1) // 2 + y * sign] + (
                    i + 1
                ) * sum(map(abs, c)):
                    return
        count[2] += 1
        for sign in (-1, 0, 1):
            walk(
                i - 1,
                [a + b * sign for a, b in zip(T, rows[i], strict=True)],
                x + sign * (1 - i % 2),
                y + sign * (i % 2),
            )

    walk(m - 1, rows[m], 1 - m % 2, m % 2)
    return count


class Checks(unittest.TestCase):
    def test_prefix(self):
        record = json.loads(Path("artifacts/campaign56/suffixprobe.json").read_text())
        for key, planes in (("original", base.MASKS), ("fitted", p.WIDE)):
            for m, *q in record[key]:
                if m in (179, 185, 192):
                    self.assertEqual(q, check(m, planes))

    def test_limits(self):
        for a, b in ((88, 102), (200, 179), (224, 225)):
            with self.assertRaises(ValueError):
                p.native(a, b)


if __name__ == "__main__":
    unittest.main()
