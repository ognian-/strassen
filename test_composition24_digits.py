"""Cross-checks for the eight digit, incidence and path panels of XXIV."""

import json
import unittest
from collections import Counter
from itertools import chain, combinations, permutations, product
from math import comb, gcd, prod
from random import Random
from zlib import decompress

from composition.campaign23 import ARCHIVE as PRIOR
from composition.campaign24 import ARCHIVE
from composition.twelve import union as u
from composition.twentyfour import digits, exchange, faces, harmonics, incidence, union
from composition.twentythree.rdic import Pricing


def read(name, root=ARCHIVE):
    return json.loads((root / (name + ".json")).read_text())


def positions(mask):
    return [j for j in range(mask.bit_length()) if mask >> j & 1]


def rank(matrix):
    rows = {}
    for m in matrix:
        while m:
            pivot = m & -m
            if pivot not in rows:
                rows[pivot] = m
                break
            m ^= rows[pivot]
    return len(rows)


def determinant(a):
    n = len(a)
    out = 0
    for p in permutations(range(n)):
        swaps = sum(i > j for i, j in combinations(p, 2))
        out += (-1) ** swaps * prod(a[k][p[k]] for k in range(n))
    return out


class ContinuedTests(unittest.TestCase):
    def test_retention(self):
        old = read("rdic", PRIOR)
        a = read("rdic")
        forced = 0
        wins = {d: w for d, w in old["winners"] if d.bit_count() <= 2}
        for d, w in wins.items():
            for i in positions(d):
                if not w & wins[d ^ (1 << i)]:
                    forced |= 1 << i
        self.assertEqual((forced, forced.bit_count()), (a["forced"], 28))
        for k, r, x, p, y, q, z in a["rows"]:
            self.assertEqual(r + p + q, comb(19, k - 28))
            if k < 40:
                self.assertEqual(p + q, 0)
            if k == 40:
                self.assertEqual((p, q), (132, 113))
            for m in (x, y, z):
                if m:
                    self.assertEqual((m & forced, m.bit_count()), (forced, k))
        for panel in a["results"]:
            seen = {}
            keep = panel["keep"]
            altered = 0
            for d, w, price in panel["cases"]:
                key = keep & ~d
                seen[key] = seen.get(key, w) & w & wins[d]
                altered += w != wins[d]
            self.assertEqual(
                (len(seen), altered, sum(not x for x in seen.values())),
                (panel["readings"], panel["altered"], panel["empty"]),
            )
        self.assertEqual([x["altered"] for x in a["results"]], [115, 9, 0])
        self.assertEqual([x["empty"] for x in a["results"]], [76, 0, 0])

    def test_decision_and_common_spanning(self):
        a = read("rdic")
        z = a["spanning"]
        p = Pricing()
        rows = [p.rows[b][i] for b, i in p.keys]

        def mod_three(drop):
            pivots = {}
            for i, row in enumerate(rows):
                if drop >> i & 1:
                    continue
                v = [x % 3 for x in row]
                for j in range(len(v) - 1, -1, -1):
                    if v[j]:
                        if j not in pivots:
                            pivots[j] = [x * v[j] % 3 for x in v]
                            break
                        s = v[j]
                        for k in range(j + 1):
                            v[k] = (v[k] - s * pivots[j][k]) % 3
            return len(pivots)

        def binary(drop):
            return rank(u.parity(v) for i, v in enumerate(rows) if not drop >> i & 1)

        self.assertEqual(z["ranks"], [binary(0), mod_three(0)])
        self.assertEqual((len(z["binary"]), z["required"].bit_count()), (33, 41))
        for i, d in z["binary"]:
            self.assertLessEqual(d.bit_count(), 2)
            self.assertGreater(binary(d), binary(d | 1 << i))
        for m, mode, prime, d in z["cases"]:
            if prime:
                size = binary if prime == 2 else mod_three
                self.assertLess(size(d | m), size(d))
        optimum = next(m for m, t, c, d in z["cases"] if t == 2 and not c)
        self.assertEqual(len(z["cases"]), 42)
        self.assertEqual([m for m, t, c, d in z["cases"] if t and not c], [optimum])
        self.assertEqual([p.keys[i] for i in positions(optimum)], [(8, 3), (8, 4), (10, 5)])
        for d, _, _ in a["results"][0]["cases"]:
            self.assertEqual(
                (binary(d), mod_three(d)), (binary(d | optimum), mod_three(d | optimum))
            )

    def test_price_collision(self):
        price, x, y = read("rdic")["repairs"][0][2]
        p = Pricing()

        def costs(d):
            return p.costs([p.keys[i] for i in positions(d)])

        self.assertEqual([p.pairs[0], p.pairs[9]], [(2, 4), (4, 16)])
        self.assertEqual(x[0] & y[0], 2)
        self.assertFalse(x[1] & y[1])
        for d, w, regrets in (x, y):
            c = costs(d)
            self.assertEqual([c[0], c[9]], price)
            for i, v in regrets:
                repaired = costs(d ^ (1 << i))
                self.assertEqual(v, repaired[0] - min(repaired))
                self.assertEqual(v, 0 if w >> i & 1 else 1788)

    def test_marked_faces(self):
        f = read("faces")
        common, loops, bases, _, orders, fixed, _ = faces.blank()
        self.assertEqual(len(f["addresses"]), 44)
        powers = list(chain.from_iterable(orders))
        # Verify the full modulus eight relation on each signed-column type.
        originals = set(f["outcomes"][f["original"][1]][1][0][1])
        checked = set()
        parities = set()
        repairs = set()
        for a, k, j, count in f["members"]:
            prices = f["prices"][j]
            self.assertEqual([i for i, t in enumerate(prices) if t == min(prices)], [9])
            if k in checked:
                continue
            checked.add(k)
            left = faces.column(a, powers)
            self.assertEqual(left, faces.column(faces.N + faces.Z - a, powers))
            matrix = [(*v, left[i]) for i, v in enumerate(fixed)]
            parities.add(tuple(x % 2 for x in left[: len(fixed)]))
            residual, rows = f["outcomes"][k]
            self.assertTrue(residual % 2)
            for x in rows[0][1]:
                self.assertNotIn(x, repairs)
                repairs.add(x)
                mark = [
                    (f["mark"] >> j & 1) + 2 * (f["first"] >> j & 1) + 4 * (x >> j & 1)
                    for j in range(27)
                ]
                self.assertTrue(x >> 26)
                self.assertTrue(all(sum(i * j for i, j in zip(mark, v)) % 8 == 0 for v in matrix))
            if k != f["original"][1]:
                self.assertTrue(originals.isdisjoint(rows[0][1]))
        self.assertEqual((len(checked), len(parities), len(repairs)), (166, 166, 273))
        self.assertEqual(sum(r[-1] for r in f["decisions"] if r[-2]), 1)
        self.assertEqual(sum(r[3] for r in f["changes"]), 4957 * 44)
        for b in bases:
            for v in u.observe(loops, b):
                self.assertTrue(any(x % 8 for x in v))

    def test_edited_classes(self):
        a = read("digits")
        self.assertEqual([sum(r[1] for r in a["records"] if r[t]) for t in (8, 9)], [640, 592])
        self.assertTrue(all(r["status"] == int(bool(r["example"])) for r in a["second"]))
        self.assertEqual((len(a["parity"]), len(a["second"])), (38, 40))
        history = []
        for k, visits, pair, j, before, after, h, q, v in digits.histories():
            if j != 20 and sorted([*pair, j]) != [14, 70, 78]:
                continue
            if j != 20:
                history.append((after, h))
            r = a["records"][k]
            for w, expected in r[8:]:
                results = []
                for b in (w, *combinations(w, 5)):
                    rows = [x for c in (*u.BASES, *b) for x in u.observe(after, c)]
                    fs = u.flags(u.reduce_flags(rows))
                    results.append(
                        next((i for i, g in enumerate(fs, 1) if rank([*g, h]) == rank(g)), 4)
                    )
                self.assertEqual(results, expected)
                if j == 20 and expected[0] == 2:
                    self.assertEqual(expected, [2] + [4] * 6)
        self.assertEqual(history[0][0], history[1][0])
        self.assertEqual({h for loops, h in history}, {3, 2066})

    def test_pivot_minimum(self):
        rng = Random(781)
        spent = 0
        # Try every supplement on small signed examples. The first
        # coordinate is removed, with possible re-rooting of other entries.
        for _ in range(96):
            rows = [tuple(rng.randrange(-3, 4) for j in range(5)) for i in range(4)]
            q = 2 * rng.randrange(16) + 1

            def move(v):
                return tuple(x - v[0] * (q >> i & 1) for i, x in enumerate(v) if i)

            original = u.reduce_flags(rows)
            actual = u.reduce_flags([move(v) for v in rows])
            bare, corrected, mask, *_ = incidence.model(original, actual, q)
            self.assertTrue(u.same(corrected, u.flags(actual)))
            paid = [move([x << d for x in v]) for d, r in enumerate(original) for m, v in r]
            for n in range(mask.bit_count()):
                for selected in combinations(paid, n):
                    addition = u.flags(u.reduce_flags(selected))
                    candidate = [u.basis(x + y) for x, y in zip(addition, bare)]
                    self.assertFalse(u.same(candidate, u.flags(actual)))
            spent += mask.bit_count()
        self.assertGreater(spent, 0)

    def test_reveals(self):
        a = read("incidence")
        edits = {i: rows for i, s, rows in read("union", PRIOR)["edited"]}
        count = cost = detectors = 0
        for item in a["incidence"]["panels"]:
            dec = item["decision"]
            if not dec:
                continue
            self.assertEqual(dec["minimum"], sum(x.bit_count() for k, x in dec["stacks"]))
            cost += dec["minimum"]
            for i, d, e, diag, sample in dec["reveals"]:
                self.assertEqual((e, diag), (edits[i][d - 1][3], edits[i][d - 1][4]))
                self.assertEqual(sum(diag), e)
                count += 1
            probe = item["detector"]
            restricted = probe["restricted"]
            zero = {i for i, (*_, x) in enumerate(probe["cases"]) if x == 0}
            self.assertTrue(set(probe["basis"]) <= zero)
            self.assertTrue(all(j in zero for i, rel in probe["dependencies"] for j, x, y in rel))
            self.assertTrue(
                set(map(tuple, restricted["terms"])).isdisjoint(map(tuple, probe["unsafe"]))
            )
            self.assertLessEqual(probe["cover"]["cost"], restricted["cost"])
            detectors += restricted["cost"]
            for (i, d, e), x in zip(probe["cases"], restricted["response"]):
                self.assertEqual(bool(x), bool(e))
        self.assertEqual((count, cost, detectors), (49, 1130, 50))
        masks = {}
        for i, p, w, x, y, m in a["digits"]["misses"]:
            self.assertTrue(x > y == 2)
            key = tuple(p), tuple(w)
            masks[key] = masks.get(key, 0) | m
        self.assertEqual(sum(m.bit_count() for m in masks.values()), 71)
        self.assertEqual(sum(m.bit_count() for p, w, m in a["digits"]["supplements"]), 117)
        self.assertEqual(
            sum(a != b for k, j, t, status in a["digits"]["records"] for a, b in status), 10
        )

    def test_spectra(self):
        a = read("harmonics")
        self.assertEqual(len(a["profile"]), 72)
        self.assertEqual(len(set(a["profile"])), 12)
        self.assertEqual(
            sum(v for i, z, d, f, r, v in a["totals"] if i and d == 2 and f == 4), 1426
        )
        for n in a["spectra"]:
            self.assertEqual(n["retained"], len(n["smith"]))
            reconstructed = []
            for history, freq in zip(harmonics.START, n["spectra"]):
                self.assertTrue(all(t & history == 0 for t, c in freq))
                self.assertTrue(all(t.bit_count() <= 4 for t, c in freq))
                reconstructed.append(
                    [
                        sum((-1) ** ((m & t).bit_count()) * x for t, x in freq)
                        for m in range(16384)
                        if not m & ~0x3111
                    ]
                )
            diff = Counter((x - y) >> 14 for x, y in zip(*reconstructed))
            self.assertEqual({k: v * 512 for k, v in diff.items()}, dict(n["counts"]))
        # Re-evaluate the initial two marked histories directly from ranks.
        width, blob = a["ranks"][0]
        block = decompress(bytes.fromhex(blob))
        for j, menu in enumerate(a["menus"]):
            indices = harmonics.slots(menu, False)
            for d, idx in enumerate(a["readings"][0][2 * j]):
                for m, want in zip(harmonics.START, a["spectra"][idx]["initial"]):
                    k = m
                    answer = 0
                    while k:
                        off = 4 * indices[k] + d
                        answer += (-1) ** k.bit_count() * (
                            (1 << (width - block[off])) - (1 << (width - block[off + 2]))
                        )
                        k = (k - 1) & m
                    self.assertEqual(answer, want)
            for v in a["readings"]:
                self.assertTrue(all(a["spectra"][x]["first"] == -1 for x in v[j * 2 + 1]))

    def test_sign_minors(self):
        for tied, m, factors, pairs in read("harmonics")["reciprocal"]:
            self.assertEqual(sum(t for p, t in pairs), 16384 >> tied)
            a = [
                [9 // ((2 + s * x) * (2 + t * y)) for (x, y), v in pairs]
                for s, t in product((-1, 1), repeat=2)
            ]
            for k in range(1, len(factors) + 1):
                minors = [
                    determinant([[r[i] for i in cols] for r in rows])
                    for rows in combinations(a, k)
                    for cols in combinations(range(len(pairs)), k)
                ]
                self.assertEqual(gcd(*minors), prod(factors[:k]))

    def test_decision_lower_bound(self):
        a = read("union")
        total = 0
        for row in a["menus"]:
            z = row["common"]
            self.assertEqual(z["lower"], z["upper"])
            self.assertEqual(
                z["lower"], (len(z["clique"]) * z["colors"]) << z["forced"].bit_count()
            )
            self.assertEqual(z["upper"], len(z["parts"]) << z["keep"].bit_count())
            self.assertEqual(sum(z["parts"]), 4095)
            self.assertTrue(all(not (x & y) for x, y in combinations(z["parts"], 2)))
            self.assertTrue(all(not (z["graph"][i] & m) for m in z["parts"] for i in positions(m)))
            # The source graphs happen to have a clique as large as the
            # minimum color count, avoiding any reliance on the coloring DP.
            self.assertTrue(
                any(
                    all(z["graph"][i] >> j & 1 for i, j in combinations(s, 2))
                    for s in combinations(range(12), z["colors"])
                )
            )
            i, d, r, x, b, c, y, e, f = row["separation"]
            self.assertLess((abs(b) - abs(c)) * (abs(e) - abs(f)), 0)
            self.assertEqual(row["labels"][:2], row["collapse"][:2])
            self.assertGreater(row["labels"][2], row["collapse"][2])
            total += z["lower"]
        self.assertEqual(total, 827392)
        self.assertEqual(Counter(m["address"][0] for m in a["menus"]), {12: 2, 13: 10, 14: 12})

    def test_star(self):
        a = read("union")["star"]
        self.assertEqual(a, union.star())
        m, z, price, demand, capacity, excess = a["control"][0]
        self.assertEqual(positions(m), [0, 1, 2, 4, 8])
        self.assertEqual((z, price, demand - 2 * capacity), (0, 3, excess))
        self.assertEqual(
            [[x[-1] for x in s] for s in a["counts"]], [[33, 334, 334, 334], [226, 334, 334, 334]]
        )

    def test_word_repairs(self):
        a = read("paths")
        for (n, (seven, eight)), baseline in zip(a["paths"], (232, 220, 223)):
            self.assertEqual([x[0] for x in seven["escaping"]], [13, 14])
            self.assertFalse(eight["escaping"])
            for track in seven["steps"]:
                for frame, tests in track:
                    self.assertEqual(tests[4][0:4], [[], [], 0, 0])
                    self.assertEqual(tests[5][0], [])
                    self.assertEqual(tests[5][1], list(range(1, 13)) if frame & 1 else [])
                    self.assertEqual(tests[4][2:], tests[5][2:])
                    for m, t in enumerate(tests[:4]):
                        escaped = (3 if frame & 1 else 0) ^ m
                        self.assertEqual(t[0], [13 + j for j in positions(escaped)])
                        self.assertEqual(t[2], escaped.bit_count())
                self.assertEqual([v[-1] - baseline for v in track[-1][1]], [4, 3, 3, 2, 0, 0])
            self.assertTrue(
                all(
                    x[0] == [] and x[-1] == eight["harmonic"]
                    for stage in eight["steps"]
                    for k, tests in stage
                    for x in tests
                )
            )

    def test_grid(self):
        a = read("paths")["grid"]
        self.assertEqual([sum(v["walks"]) for v in a], [108, 146, 96, 96, 146, 108])
        for v in a:
            x = v["bits"]
            self.assertEqual(int(f"{x:08b}"[::-1], 2), v["other"])
            self.assertEqual((x << 2 & 255) | (x >> 6), v["turn"])
            self.assertEqual(v["turn_changes"], 0 if x ^ v["turn"] == 255 else 368)
            self.assertEqual(sum(b for k, b in v["shapes"]), 429)

    def test_grid_joint_probes(self):
        rows = read("grid")["rows"]
        walks = {tuple(p["cells"]): p["walks"] for p in read("paths")["grid"]}
        w = list(zip(*(walks[tuple(r["sites"])] for r in rows)))
        v = list(zip(*(r["values"] for r in rows)))
        self.assertEqual(max(len(set(x)) for x in v), 2)
        self.assertEqual(len(set(zip(*w))), 3)
        self.assertEqual(len(set(zip(v[3], v[5], v[9]))), 6)
        freq = Counter(v)
        self.assertEqual(
            sum(
                prod(freq[x] for x in group)
                for group in combinations(freq, 3)
                if len(set(zip(*group))) == 6
            ),
            114688,
        )
        hybrid = [
            (j + 1, i) for j, t in enumerate(w) for i, x in enumerate(v) if len(set(zip(t, x))) == 6
        ]
        self.assertEqual(len(hybrid), 320)
        self.assertEqual(sorted(set(j for j, i in hybrid)), [2, 4, 5, 8, 13])
        self.assertEqual(min(hybrid), (2, 5))

    def test_character_words(self):
        a = read("exchange")
        for trial in a["checks"]:
            fixed, first, coherent = trial["controls"]
            self.assertTrue(coherent["equal"])
            self.assertFalse(first["same_modes"])
            for c in trial["controls"]:
                first_diff = None
                for n, t in enumerate(c["table"], 1):
                    for w, pair in zip(product(a["alphabet"], repeat=n), t, strict=True):
                        if pair[0] != pair[1] and first_diff is None:
                            first_diff = [list(w), *pair]
                        if w == exchange.SWAP:
                            self.assertEqual(pair, [c[j]["swap"] for j in "ab"])
                self.assertEqual(c["first"], first_diff)
                self.assertEqual(first_diff is None, c["equal"] or c["simultaneous"])
                if c["same_modes"] and first_diff is not None:
                    self.assertEqual(first_diff[0], [1, 1])
        self.assertEqual(
            [t["controls"][0]["first"] for t in a["checks"][:2]],
            [[[1, 1], 18, 21], [[1, 1], 18, 15]],
        )
        for i, j in product(range(3), repeat=2):
            # In the signed three-step exchange the middle operation
            # uses i-j, and the final one uses j+(i-j).
            self.assertEqual(
                exchange.schedule(exchange.SWAP, i, j), tuple(k for k in (j, (i - j) % 3, i) if k)
            )


if __name__ == "__main__":
    unittest.main()
