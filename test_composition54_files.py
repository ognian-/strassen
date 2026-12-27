"""Independent checks for LIV's whole files, retrieval and turn measurements."""

import json
import sys
from bisect import bisect_right
from collections import Counter
from fractions import Fraction
from itertools import pairwise
from unittest import TestCase

from composition.campaign54 import ARCHIVE
from composition.fiftyfour import filereport, filetrial, fileturns
from composition.fiftyfour._filecontrols import (
    CODECS,
    STRIDES,
    frame,
    read_at,
    sweep,
    versions,
)
from composition.fiftyfour._files import cohort, source
from composition.fiftyfour._fileturns import extremum, score


def saved(name):
    return json.loads((ARCHIVE / f"{name}.json").read_text())


def brute_subsets(items, limit):
    """Meet in the middle, independent of the sparse budget frontier."""

    def half(seq):
        rows = [(0, 0, 0)]
        for g, n, v in seq:
            rows += [(p + n, w + v, mask | (1 << (g - 1))) for p, w, mask in rows]
        return rows

    cut = len(items) // 2
    right = sorted(half(items[cut:]))
    costs = []
    opt = []
    best = (0, 0, 0)
    for p, w, mask in right:
        best = max(best, (w, -p, -mask))
        costs.append(p)
        opt.append(best)
    best = (0, 0, 0)
    for p, w, mask in half(items[:cut]):
        if p <= limit:
            v, q, id2 = opt[bisect_right(costs, limit - p) - 1]
            best = max(best, (v + w, q - p, id2 - mask))
    v, p, m = best
    return [v, -p, -m]


def allpaths(d):
    rem = Counter(pairwise(d))
    alphabet = sorted(set(d))

    def visit(a, left):
        if not left:
            yield bytes([a])
            return
        for b in alphabet:
            if rem[a, b]:
                rem[a, b] -= 1
                yield from (bytes([a]) + r for r in visit(b, left - 1))
                rem[a, b] += 1

    return visit(d[0], len(d) - 1)


class Files(TestCase):
    def test_sources(self):
        for t in range(4):
            self.assertEqual(len(cohort(t)), 40)
            for g in range(1, 18):
                d = source(t, g)
                self.assertEqual(sorted(d), sorted(source(t, g, "shuffle")))
                if g <= 12:
                    self.assertEqual(len(d), 4093 + t)
                if 7 <= g <= 9:
                    w = 2 if g == 9 else 4
                    e = source(t, g, "records")
                    self.assertEqual(
                        sorted(zip(*[iter(d)] * w)), sorted(zip(*[iter(e)] * w))
                    )
                    self.assertEqual(d[len(d) // w * w :], e[len(e) // w * w :])
                if 10 <= g <= 12:
                    e = source(t, g, "euler")
                    self.assertEqual(Counter(pairwise(d)), Counter(pairwise(e)))
                    self.assertEqual((d[0], d[-1]), (e[0], e[-1]))
                    self.assertNotEqual(filetrial.triples(d), filetrial.triples(e))
        if sys.version_info[:3] == (3, 14, 10):
            panel = saved("filetrial")
            self.assertEqual(versions(), panel["libraries"])
            self.assertEqual(filetrial.manifest(), panel["sources"])

    def test_wrappers(self):
        for c in CODECS:
            if c == 131 and sys.version_info < (3, 14):
                continue
            for s in STRIDES:
                for d in (b"", b"p", bytes(range(256)) + b"q"):
                    b = frame(c, d, s)
                    self.assertEqual(sweep(b), d)
                    for i in [0, 63, 64, 127, 128, 255, 256]:
                        if i >= len(d):
                            continue
                        n = (
                            1
                            if not c
                            else (len(d) if not s else min(s, len(d) - i // s * s))
                        )
                        self.assertEqual(read_at(b, i), (d[i], n))
                    with self.assertRaises(IndexError):
                        read_at(b, len(d))
        data = bytes(range(200))
        b = frame(128, data, 64)
        with self.assertRaises(ValueError):
            sweep(b[:6] + b"\xff" * 4 + b[10:])
        with self.assertRaises(ValueError):
            sweep(b[:4] + b"\x07" + b[5:])
        with self.assertRaises(ValueError):
            sweep(frame(0, data, 0)[:-1])
        # Poison the first member. A later directory entry still works alone.
        start = 6 + 3 * 4
        self.assertEqual(read_at(b[:start] + b"\x00" + b[start + 1 :], 196), (196, 8))

    def test_recovery(self):
        files = filereport.load(ARCHIVE)
        table = saved("filereport")
        self.assertEqual(filereport.run({}, ARCHIVE), table)
        for label, methods in table["subsets"].items():
            t, group = label.split(".")
            groups = filereport.ALL if group == "all" else filereport.ORDINARY
            for m, pairs in methods.items():
                for j, witnesses in enumerate(pairs):
                    items = []
                    for g in groups:
                        r = files[f"{t}.{g}.original"]
                        items.append((g, r[m][j], r["NativeRaw/0"][0]))
                    for limit, w in zip(filereport.LIMITS, witnesses, strict=True):
                        self.assertEqual(brute_subsets(items, limit), w)
        self.assertEqual(table["strict"]["0-64"], ["3.7.shuffle"])
        for t in (2, 3):
            totals = table["totals"][f"{t}.unplanted"]
            self.assertLess(totals["WrappedSelector/64"][0], totals["Book/64"][0])
            self.assertLess(totals["Book/64"][0], totals["NativeRaw/0"][0])

    def test_turn_moments(self):
        # Include open and closed trails, loops and repeated arcs.
        for d in (
            [2, 3, 7, 2, 7, 3] * 2 + [2],
            [2, 3, 7, 2, 7, 3] * 2 + [2, 2, 7],
            [2, 3, 2, 7, 2, 3, 2, 7, 3, 7, 3, 7, 2, 3],
        ):
            scores = list(map(score, allpaths(d)))
            n, _, m, v = fileturns.moments(d)
            self.assertEqual(n, len(scores))
            self.assertEqual(m, Fraction(sum(scores), n))
            self.assertEqual(v, Fraction(sum(x * x for x in scores), n) - m * m)
            if d[-1] != d[0]:
                self.assertEqual(extremum(d, 1)[0], min(scores))
                self.assertEqual(extremum(d, -1)[0], max(scores))
        # One disconnected cycle would incorrectly reduce this score by one.
        self.assertEqual(score([2, 3, 2]), 1)
        with self.assertRaises(ValueError):
            extremum([2, 3, 2], 1)

    def test_bounds(self):
        report = saved("fileturns")
        self.assertEqual(fileturns.run({}, ARCHIVE), report)
        for row in report["files"].values():
            low, high = row["extrema"]
            self.assertLess(low[0], 0)
            self.assertGreater(high[0], 0)
            self.assertLess(Fraction(*row["two_sided_bound"]), Fraction(604, 1_000_000))

    def test_paid_reversals(self):
        # Width one suffices through length five on named bytes by the size
        # bounds in campaign54_fileturns. Use the independent pilot transitions.
        from functools import cache
        from itertools import product

        from composition.fiftyfour._motioncodec import read
        from composition.liv_pilot.frames import START, VALUES, G, L, change, record

        @cache
        def options(mode, state, x):
            return [
                (len(record(state[1], x, j)), change(mode, state, j)) for j in range(10)
            ]

        @cache
        def suffix(seq, mode, state):
            if not seq:
                return 0
            return min(
                bits + suffix(seq[1:], mode, new)
                for bits, new in options(mode, state, seq[0])
            )

        def price(seq, mode):
            reset = sum(min(b for b, _ in options(mode, START, x)) for x in seq)
            return 6 + (min(reset, suffix(seq, mode, START)) + 7) // 8

        report = saved("filewitness")
        for n, num, multi, total, reversals in report["rows"]:
            groups = {}
            for s in product(VALUES, repeat=n):
                groups.setdefault(
                    (s[0], s[-1], frozenset(Counter(pairwise(s)).items())), []
                ).append(s)
            self.assertEqual(len(groups), num)
            repeated = [L for L in groups.values() if len(L) > 1]
            self.assertEqual((len(repeated), sum(map(len, repeated))), (multi, total))
            found = []
            for rows in repeated:
                prices = [(list(s), price(s, G), price(s, L)) for s in rows]
                gaps = [a - b for _, a, b in prices]
                if min(gaps) < 0 < max(gaps):
                    found.append(prices)
            self.assertEqual(
                found, [[(s, a[0], b[0]) for s, a, b in group] for group in reversals]
            )
            for group in reversals:
                for s, a, b in group:
                    for m in (a, b):
                        self.assertEqual(read(bytes.fromhex(m[2])), bytes(s))
            suffix.cache_clear()
