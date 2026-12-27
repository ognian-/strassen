"""Independent replay of LIV sheared Pascal checkpoints and search thresholds."""

import json
from bisect import bisect_right
from fractions import Fraction
from hashlib import sha256
from itertools import accumulate, combinations, product
from random import Random
from tempfile import TemporaryDirectory
from unittest import TestCase

import numpy as np

from composition.campaign54 import ARCHIVE
from composition.fiftyfour._pascalstates import check, choices, native, variants
from composition.fiftyfour._passages import decoder, encode
from composition.fiftyfour.pascaldata import unpack
from composition.fiftyfour.passages import count, lines, usage
from composition.fiftythree._packing import fits


def change(x, y, state):
    if not state:
        return x
    # Rational half-away-from-zero, independent of the integer array law.
    z = abs(Fraction(y, 1 << (state - 1))) + Fraction(1, 2)
    return ((x + (1 if y >= 0 else -1) * int(z) + 512) % 1024) - 512


def schedule(model, X):
    sequence = []
    blocks = []
    a, b = model["lengths"]
    for q, h, u, v, c in model["blocks"]:
        i = len(sequence)
        row = X[i : i + h]
        sequence.extend((change(x, y, q), y) for x, y, *_ in row[:-1])
        sequence.append(row[-1][:2])
        blocks.append([h, u, v, c])
    return sequence, (a, b, 0, blocks)


def probes(n, j):
    rng = Random(54092117 + j)
    calls = []
    for _ in range(128):
        k = rng.randrange(n)
        d = rng.choice([1, -1, 17, -17, 257, -257, 1021, -1021])
        for _ in range(32):
            calls.append(k)
            k = (k + d) % n
    return calls


class TestPascalStates(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((ARCHIVE / "pascalstates.json").read_text())
        cls.sources = list(
            unpack(json.loads((ARCHIVE / "pascaldata.json").read_text()))
        )

    def test_strides_and_seeds(self):
        for j, ((_, _, X), row) in enumerate(
            zip(self.sources, self.report["files"], strict=True)
        ):
            ids = probes(len(X), j)
            data = b"".join(v.to_bytes(2, "little") for v in ids)
            self.assertEqual(sha256(data).hexdigest(), row["trace"])
            for name in ("pair.carry", "one.carry", "pair.own", "one.own"):
                pos = 0
                for q, h, *_ in row["models"][name]["blocks"]:
                    i = pos - 1 if name.endswith("carry") else pos + h - 1
                    x, y, _ = X[i]
                    self.assertEqual(
                        q,
                        min(range(8), key=lambda s: abs(change(x, y, s))) if pos else 0,
                    )
                    pos += h
                self.assertEqual(pos, len(X))

    def test_shortest(self):
        # Exhaust the quoted widths and orientations on several complete blocks.
        for j in (0, 5, 11):
            _, _, X = self.sources[j]
            group = self.report["files"][j]["models"]
            for model in ("pair.select", "one.select"):
                price = group[model]["blocks"]
                pos = 0
                for z, (s, h, u, v, c) in enumerate(price):
                    if z in (1, len(price) - 1):
                        sample = X[pos : pos + h]
                        cost = []
                        for q in range(8):
                            shifted = [
                                (change(x, y, q), y) for x, y, _ in sample[:-1]
                            ] + [sample[-1][:2]]
                            for a, b in product(range(1, 13), repeat=2):
                                k = sum(not fits(x, y, a, b) for x, y in shifted)
                                if k <= 1 << b:
                                    cost.append(((h * (a + b) + 22 * k + 63) // 64, q))
                        self.assertEqual(
                            min(cost), ((h * (u + v) + 22 * c + 63) // 64, s)
                        )
                    pos += h

    def test_reader(self):
        with TemporaryDirectory() as folder:
            fn = native(folder)
            j = 0
            _, _, X = self.sources[j]
            r = self.report["files"][j]
            query = np.array(probes(len(X), j), dtype=np.uint16)
            for name in ("carry", "own", "restart", "select", "static"):
                model = r["models"]["pair." + name]
                sequence, plan = schedule(model, X)
                states = [b[0] for b in model["blocks"]]
                orig = encode(sequence, plan, "compact")
                for style, policy, flags in choices(True, name):
                    key = "pair." + name + "." + style
                    data = variants(orig, plan, states, name, **flags)
                    _, digest, ledger = r["records"][key]
                    self.assertEqual(sha256(data).hexdigest(), digest)
                    got, table, mask = check(
                        fn,
                        data,
                        policy,
                        (np.array([len(query)], dtype=np.int32), query),
                    )
                    self.assertEqual(mask, model["rank"][3])
                    self.assertEqual(got.tolist(), [list(k[:2]) for k in X])
                    self.assertEqual(table.tolist(), [ledger[0], ledger[-1]])

    def test_physical(self):
        # Use the original Pascal reader on every actual carried payload,
        # adding one predecessor retrieval on a missed state lookup.
        for j in (0, 8):
            _, _, X = self.sources[j]
            r = self.report["files"][j]
            model = r["models"]["pair.carry"]
            sequence, plan = schedule(model, X)
            original = encode(sequence, plan, "compact")
            (_, _, _, _, opening), read = decoder(original, "compact")
            starts = list(accumulate([b[1] for b in model["blocks"]], initial=0))
            accesses = []
            prior = None
            repeats = replays = 0
            for i in probes(len(X), j):
                x, y, S, q = read(i)
                b = bisect_right(starts, i) - 1
                self.assertEqual((x, y), sequence[i])
                if b and i + 1 < starts[b + 1]:
                    if prior != b:
                        S.extend(read(starts[b] - 1)[2])
                        prior = b
                        replays += 1
                    else:
                        repeats += 1
                accesses.append((lines(S), (*count(S), q)))
            ledger = r["records"]["pair.carry.remember"][2]
            row = ledger[-1]
            self.assertEqual(row[8:10], [replays, repeats])
            self.assertEqual(
                usage(accesses, range(len(accesses)), lines(opening)),
                [
                    row[0],
                    ledger[0][3],
                    row[3],
                    row[4],
                    row[5],
                    row[6],
                    row[1],
                    row[7],
                    row[2],
                ],
            )

    def test_gap_needed(self):
        # The same bytes (except the rank) can move a nonzero entry.
        left = [(0, 0), (1, 0), (0, 0), (0, 0)]
        right = [(0, 0), (0, 0), (1, 0), (0, 0)]
        files = []
        for source, lengths in ((left, [1, 2, 1]), (right, [2, 1, 1])):
            encoded = encode(
                source, (1, 2, 0, [[h, 2, 2, 0] for h in lengths]), "compact"
            )
            files.append(encoded)
            _, read = decoder(encoded, "compact")
            self.assertEqual([read(i)[:2] for i in range(4)], source)
        self.assertEqual(files[0][:-1], files[1][:-1])
        self.assertNotEqual(files[0][-1], files[1][-1])

    def test_backward_bound(self):
        # On the finite ordinal problem, enumerate legal equal-prefix oracle
        # answers. Every deterministic interrogator must distinguish the long
        # word with its first t positions marked from every short extension.
        for a in range(1, 9):
            for cut in range(1, a + 1):
                for t in range(cut):
                    extra = list(combinations(range(t, a), cut - t))
                    for ask in combinations(range(a), a - cut):
                        self.assertTrue(
                            any(set(ask).isdisjoint(mask) for mask in extra)
                        )
                for bits in product((0, 1), repeat=a):
                    high = next(
                        (
                            sum(bits[: i + 1])
                            for i in range(a - 1, cut - 2, -1)
                            if bits[i]
                        ),
                        0,
                    )
                    self.assertEqual(high >= cut, sum(bits) >= cut)

    def test_thresholds(self):
        bids = self.report["totals"]
        for i, name in enumerate(self.report["orders"][1:], start=1):
            t = self.report["tariffs"][name]
            for rates, metric in (("words", 1), ("misses", 3), ("comparisons", 2)):
                for winner, lo, hi in t[rates]:
                    for value in (
                        Fraction(lo),
                        Fraction(hi) if hi else Fraction(lo) + 100000,
                    ):

                        def score(k, i=i, metric=metric, value=value):
                            size, rows = bids[k]

                            def field(j):
                                return rows[0][j] + rows[i][j]

                            return (
                                size
                                + (field(1) if metric == 2 else 0)
                                + value * field(metric)
                            )

                        self.assertEqual(score(winner), min(map(score, bids)))
