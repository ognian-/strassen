"""Independent checks for the sharp 94 guard in the Collatz scope assessment."""

import json
import unittest
from collections import Counter, defaultdict
from fractions import Fraction as Q
from itertools import pairwise, product
from pathlib import Path

from composition import collatz_decision as decision
from composition.campaign51_pilot import path

DATA = json.loads(
    (Path(__file__).parent / "artifacts/campaign53_decision.json").read_text()
)


def chronology(a):
    return "".join(str(x % 2) for x, _ in a[:-1])


def heights(bits, initial=1):
    q = Q(initial)
    for bit in reversed(bits):
        yield q
        q = (2 * q + int(bit)) / (3 if bit == "1" else 1)
    yield q


def crossing(a, b):
    i = max(
        i
        for i, ((x, j), (y, s)) in enumerate(zip(a, b, strict=True))
        if 3**j * y < 3**s * x
    )
    return i, a[i][1] - b[i][1]


class DecisionGuard(unittest.TestCase):
    def test_records(self):
        self.assertEqual(decision.lower(), DATA["lower"])
        self.assertEqual(decision.initial_ones(), DATA["prefix_states"])
        self.assertEqual(decision.minimum_control(), DATA["minimum_control"])
        for row in DATA["examples"]:
            self.assertEqual(decision.witness(row["k"]), row)

    def test_predecessors_by_length(self):
        rows = []
        # Beyond seven bits, the first height already exceeds the cap.
        for lag in (3, 4):
            self.assertGreater(2**8 * (3**lag - 3 ** (lag - 1)), 94 * 3**lag)
            for e in range(1, 3 ** (lag - 1) + 1):
                for n in range(lag, 8):
                    for bits in product("01", repeat=n - 1):
                        w = "1" + "".join(bits)
                        if w.count("1") != lag:
                            continue
                        x = 3**lag + e
                        for b in reversed(w):
                            x = 2 * x if b == "0" else (2 * x - 1) // 3
                        trace = list(path(x, n))
                        if chronology(trace) != w or trace[-1][0] != 3**lag + e:
                            continue
                        peak = max(heights(w, 3**lag - e))
                        if peak <= 94:
                            rows.append((lag, e, w, x - 2**n, str(peak)))
        saved = [
            (
                s["lag"],
                s["error"],
                s["incoming"],
                s["incoming_residue"],
                s["minimum_peak"],
            )
            for s in DATA["lower"]["branches"]
        ]
        self.assertEqual(sorted(rows), sorted(saved))

    def test_continuations_by_integer_residues(self):
        # The candidate is odd at the crossing. Every ten-bit future occurs.
        for row in DATA["lower"]["branches"]:
            lag, e = row["lag"], row["error"]
            reached = Counter()
            for y in range(1, 1024, 2):
                x = 3**lag * y + e
                a, b = list(path(x, 10)), list(path(y, 10))
                c = chronology(b)
                matches = [s for s in row["leaves"] if c.startswith(s[0])]
                self.assertEqual(len(matches), 1)
                leaf = matches[0]
                reached[leaf[0]] += 1
                n = len(leaf[0])
                self.assertEqual(chronology(a)[:n], leaf[1])
                for i in range(n + 1):
                    X, j = a[i]
                    Y, k = b[i]
                    h = lag + j - k
                    v = Q(3) ** h * (Y + 1) - X
                    self.assertFalse(X == Y and h == 0)
                    if i:
                        self.assertGreaterEqual(v, Q(3) ** h)
                low = max(heights(row["incoming"] + leaf[1], v))
                if leaf[2] == "over cap":
                    self.assertGreater(low, 94)
                elif leaf[2] == "forced ones":
                    self.assertEqual(low, 94)
                    cycle = leaf[3]
                    self.assertEqual(v, cycle[0])
                    self.assertIn(cycle[-1], cycle[:-1])
                    self.assertNotIn(1, cycle)
                    for left, right in pairwise(cycle):
                        self.assertEqual(2 * right, 3 * left - 1 if left % 2 else left)
                elif leaf[2] == "closed set":
                    self.assertEqual((h, v), (-2, 1))
                else:
                    self.assertEqual(leaf[2], "nine-step replacement")
                    self.assertEqual(row["incoming"] + leaf[1], "101001100")
            self.assertEqual(len(reached), len(row["leaves"]))

    def test_candidates_and_padding(self):
        for row in DATA["examples"][:3]:
            u = int(row["start"])
            n = row["steps"]
            x = list(path(u, n))
            self.assertEqual(chronology(x), "1" * row["initial_ones"] + row["suffix"])
            self.assertEqual(max(heights(chronology(x))), 94 + Q(row["peak_excess"]))
            # Independently enumerate the full possible interval of differences.
            found = []
            for d in range(1, 2 ** row["zeros"]):
                y = list(path(u - d, n))
                if x[-1] == y[-1]:
                    found.append((d, *crossing(x, y)))
            self.assertEqual(found, [(d, row["crossing"], 3) for d in (1, 2, 3)])
        for k in range(1, 13):
            for d in range(1, 2**k):
                r = d
                zeros = 0
                for _ in range(3 * k):
                    zeros += r % 2
                    r = (r - 1) // 2 if r % 2 else 3 * r // 2
                if zeros <= k and r + 1 < 2 ** (k - zeros):
                    self.assertEqual(r, 0)
                    if zeros <= 2:
                        self.assertIn(d, (1, 2, 3))

    def test_all_history_queries(self):
        stats = Counter()
        for k in range(1, 15):
            lower = defaultdict(list)
            for u in range(1, 4097):
                x = list(path(u, k))
                earlier = lower[x[-1]]
                m = max(heights(chronology(x)))
                key = "through70" if m <= 70 else "additional" if m <= 94 else "outside"
                stats[key] += 1
                if earlier:
                    stats[key + "_yes"] += 1
                    if m <= 94:
                        self.assertTrue(any(crossing(x, y)[1] <= 2 for y in earlier))
                earlier.append(x)
        self.assertEqual(stats, DATA["benchmark"])

    def test_minimum_by_offset_classes(self):
        # Reconstruct the entire class using residues instead of terminal values.
        def offsets(k, s, r):
            if not s:
                yield 0
                return
            if k > s:
                yield from offsets(k - 1, s, r)
            unit = 1 << (k - 1)
            if (r - unit) % 3 == 0:
                for v in offsets(k - 1, s - 1, ((r - unit) // 3) % 3 ** (s - 1)):
                    yield 3 * v + unit

        ex = DATA["minimum_control"]
        k, s = ex["steps"], ex["odd"]
        u = int(ex["start"])
        x = list(path(u, k))
        self.assertEqual(chronology(x), ex["word"])
        self.assertEqual(x[-1], (int(ex["endpoint"]), s))
        self.assertEqual(max(heights(ex["word"])), Q(ex["guard"]))
        base = (x[-1][0] << k) - 3**s * u
        all_offsets = sorted(offsets(k, s, base % 3**s))
        self.assertEqual(len(all_offsets), ex["class_size"])
        self.assertIn(base, all_offsets)
        gaps = [(d - base) // 3**s for d in all_offsets if d > base]
        self.assertEqual(gaps, [1, 4, 5, 7, 9, 17])
        self.assertEqual(
            [[d, *crossing(x, list(path(u - d, k)))] for d in gaps],
            ex["smaller_gap_date_lag"],
        )
