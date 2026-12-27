"""Independent checks for the geometric compression assessment, without held sources."""

import json
import unittest
from bisect import bisect_left
from collections import Counter
from itertools import chain, combinations, product
from math import comb

from composition.liv_pilot import bytebook as book
from composition.liv_pilot import frames, shells
from composition.liv_pilot.__main__ import BASE


def data(name):
    return json.loads((BASE / f"{name}.json").read_text())


def spiral(n):
    x = y = 0
    dx, dy = 1, 0
    p = [(x, y)]
    run = 1
    while len(p) < n:
        for _ in range(2):
            for _ in range(run):
                x, y = x + dx, y + dy
                p.append((x, y))
            dx, dy = -dy, dx
        run += 1
    return p[:n]


def channel(ordered):
    P = spiral(32)
    return [
        [
            {
                i + 1
                for i, (u, v) in enumerate(P)
                if max(abs(x - u), abs(y - v)) == r and (i >= j or not ordered)
            }
            for j, (x, y) in enumerate(P)
        ]
        for r in range(1, 6)
    ]


def clique(test, rows, labels):
    for i, j in combinations(labels, 2):
        test.assertTrue(any({i, j} <= row for row in rows))


def verify(test, rows, word, limit):
    for row in rows:
        possible = {word[i - 1] for i in row}
        test.assertEqual(len(possible), len(row))
        test.assertTrue(possible <= set(range(limit)))


class Shells(unittest.TestCase):
    def test_long_straight_side(self):
        for r in range(1, 13):
            x0 = 5 * r + 1
            width = r * (2 * r + 1) + 1
            full = list(product(range(x0, x0 + r), range(-r, r + 1)))
            full.append((x0 + r, -r))
            self.assertEqual(len(full), width)
            for p, q in combinations(full, 2):
                _a, b = p
                x, y = q
                cx, cy = x - r, b + (r if y > b else -r)
                self.assertGreater(cx, 2 * r + abs(cy))
                for u, v in (p, q):
                    self.assertLess(shells.index(cx, cy), shells.index(u, v))
                    self.assertEqual(max(abs(cx - u), abs(cy - v)), r)
            for cx in range(x0 - r, x0 + r + 1):
                for cy in (-2 * r, 0, 2 * r):
                    S = [
                        (x, y)
                        for x, y in product(
                            range(cx - r, cx + r + 1), range(cy - r, cy + r + 1)
                        )
                        if shells.index(x, y) > shells.index(cx, cy)
                        and max(abs(x - cx), abs(y - cy)) == r
                    ]
                    self.assertEqual(len(S), 4 * r)
                    self.assertEqual(
                        len({((2 * r + 1) * x + y) % width for x, y in S}), 4 * r
                    )
                    h = cx % r
                    hints = {
                        (0, (x % r), y // (2 * r) % 2)
                        if x % r != h
                        else (1, ((2 * r + 1) * ((x - h) // r) + y) % (2 * r + 2))
                        for x, y in S
                    }
                    self.assertEqual(len(hints), 4 * r)

    def test_positions(self):
        for i, p in enumerate(spiral(4097), 1):
            self.assertEqual(p, shells.point(i))
            self.assertEqual(i, shells.index(*p))
        for r in (10**5, 10**24):
            for corner in range(5):
                m = (2 * r - 1) ** 2 + 2 * r * corner
                for x in range(m - 1, m + 3):
                    self.assertEqual(x, shells.index(*shells.point(x)))
        self.assertIn([32, 19, 28], data("shells")["prefixes"]["missing"])

    def test_all_certificates(self):
        for cohort in ("free", "forward"):
            panel = channel(cohort == "forward")
            for rows, evidence in zip(
                [*panel, list(chain(*panel))], data("shells")[cohort], strict=True
            ):
                self.assertEqual(max(map(len, rows)), evidence["public"])
                clique(self, rows, evidence["clique"])
                self.assertEqual(len(evidence["clique"]), evidence["hidden"])
                verify(self, rows, evidence["code"], evidence["hidden"])
                diffs = {
                    (i - 1) ^ (j - 1) for row in rows for i, j in combinations(row, 2)
                }
                self.assertEqual(set(range(1, 32)) - diffs, set(evidence["unused_xor"]))

    def test_disclosure(self):
        panel = channel(False)
        cert = data("shells")
        b = cert["binary_only"]
        e = cert["exact"]
        rows = [row for i, row in enumerate(panel[2]) if (i & 17).bit_count() % 2]
        self.assertIsNotNone(shells.clique(shells.graph(rows), 12))
        self.assertEqual(
            [e["size"], sum(v for _, _, v in e["read_prices"])], [20356] * 2
        )
        self.assertEqual(sum(e["rejected"]) + e["size"], 1 + sum(e["prefixes"][1:-1]))
        self.assertEqual({m for m, *_ in b["obstructions"]}, set(range(32)) - {17})
        for m, r, z, proof in b["obstructions"]:
            rows = [
                row
                for i, row in enumerate(panel[r - 1])
                if (i & m).bit_count() % 2 == z
            ]
            self.assertGreater(len(proof), 8 if r == 1 else 16)
            clique(self, rows, proof)
        for mask, enc, binary in [
            (b["mask"], b["code"], True),
            (e["few_reads"], e["code"]["few_reads"], False),
            (e["one_product"], e["code"]["one_product"], False),
        ]:
            for rows, codes in zip(panel, enc, strict=True):
                k = max(map(len, rows))
                for z, code in enumerate(codes):
                    sub = [row for i, row in enumerate(rows) if mask >> i & 1 == z]
                    verify(self, sub, code, 1 << (k - 1).bit_length() if binary else k)
        for i in range(32):
            a, c, d, f, g = (i >> j & 1 for j in range(5))
            self.assertEqual(e["few_reads"] >> i & 1, 1 - f if g and not d else a)
            self.assertEqual(
                e["one_product"] >> i & 1, a ^ c ^ f ^ ((c ^ d) & (c ^ f ^ g))
            )

    def test_stripe_lower_bound(self):
        # The cap rows in one vertical period, and just the sides elsewhere.
        for r in range(1, 5):
            L = 2 * r
            for t in range(1, L + 1):
                for H in combinations(range(L), t):
                    cap = {0, L} | {y - H[0] for y in H}
                    A = [
                        (x, y)
                        for x, y in product(range(L + 1), repeat=2)
                        if y in cap or x in (0, L)
                    ]
                    self.assertEqual(len(A), 8 * r + (2 * r - 1) * (t - 1))
                    E = set()
                    for i, (x, y) in enumerate(A):
                        for j, (a, b) in enumerate(A[:i]):
                            # Choose an extreme y row and place x on a side through
                            # the other point. Both sides work at non-cap rows.
                            u, v = (y, a) if y in cap else (b, x)
                            cx = v + r if v <= min(x, a) else v - r
                            cy = u + r if u <= min(y, b) else u - r
                            if y not in cap and b not in cap:
                                cx = cy = r
                            self.assertIn((cy - r + H[0]) % L, H)
                            self.assertEqual(max(abs(cx - x), abs(cy - y)), r)
                            self.assertEqual(max(abs(cx - a), abs(cy - b)), r)
                            E.add((i, j))
                    self.assertEqual(len(E), comb(len(A), 2))


def cover(A):
    """Independent optimization by interval unions at the shadow price."""

    def take(rows):
        value = max(v for v, _, _ in rows)
        return (
            value,
            set.union(*(s for v, s, _ in rows if v == value)),
            sum(n for v, _, n in rows if v == value),
        )

    far = (2 * len(A), {2 * len(A)}, 1)
    near = {}
    for x in sorted(A):
        for j in tuple(near):
            if j + 2 < x:
                far = take([far, near.pop(j)])
        new = []
        for j, (v, loads, c) in [(-10, far), *near.items()]:
            extra = range(max(j + 2, x - 1), x + 2)
            inside = sum(y in A for y in extra)
            new.append(
                (
                    v - 8 + 6 * len(extra) - 2 * inside,
                    {t + 4 - 2 * inside for t in loads},
                    c,
                )
            )
        near[x] = take(new)
    return take([far, *near.values()])


class Bytes(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        rows = book.records()
        active = [x for x, _ in rows if x < 65536]
        cls.active = set(active)
        cls.codes = book.books(rows, active, book.prefix(active)[0])

    def test_union(self):
        self.assertEqual(
            cover(self.active),
            (29512, {12418}, 52907793607425320455539393943162667296358400),
        )

    def test_census(self):
        # A binary search at each width supplies the minimum price independently.
        prices = data("bytebook")["formats"]
        for name, code in self.codes.items():
            levels = {
                u: sorted(x for x, c in code.items() if len(c) == u)
                for u in set(map(len, code.values()))
            }
            lengths = Counter()
            for y in range(65536):
                h = 17
                for b, points in levels.items():
                    i = bisect_left(points, y)
                    d = min(abs(y - p) for p in points[max(0, i - 1) : i + 1])
                    h = min(h, b + 2 + 2 * d.bit_length())
                lengths[h] += 1
            self.assertEqual(lengths, Counter(dict(prices[name]["winning_lengths"])))
            self.assertEqual(
                sum(a * b for a, b in lengths.items()), prices[name]["bits"]
            )
        self.assertEqual(self.codes["graded"][3], "000001")
        self.assertEqual(self.codes["graded"][4], "100000000000")

    def test_hostile_records(self):
        q = self.codes["joint"]
        last = max(q)
        for x, target in [(last, 0), (last, 65535), (65549, 65535), (4, 4), (2, 0)]:
            raw = book.pack("1" + q[x] + book.gamma(target - x))
            self.assertEqual(book.decode(raw, 1, q), target.to_bytes(2, "big"))
        for raw in [
            b"",
            b"\0",
            b"\xff\xff\xff",
            b"\0\0\1",
            b"\0" * 4,
            book.pack("1" + q[last] + "1"),
            book.pack("1" + q[2] + book.gamma(-3)),
        ]:
            with self.assertRaises(ValueError):
                book.decode(raw, 1, q)


def brute(mode, source):
    points = spiral(9) if mode == 2 else [(i, 0) for i in range(9)]
    i = 0
    best = 9999
    found = set()
    for path in product(range(10), repeat=len(source)):
        i = 0
        dx, dy = 1, 0
        total = 0
        for x, j in zip(source, path, strict=True):
            if j == 0:
                total += 9
                continue
            a, b = points[i]
            q = (a + dx, b + dy)
            if q not in points:
                q = a - dx, b - dy
            u, v = points[j - 1]
            total += (3 if q == (u, v) else 6) + 2 * abs(
                x - frames.VALUES[j - 1]
            ).bit_length()
            if (a, b) != (u, v):
                if abs(a - u) < abs(b - v):
                    dx, dy = 0, 1 if b < v else -1
                else:
                    dx, dy = 1 if a < u else -1, 0
            i = j - 1
        if total < best:
            best = total
            found = set()
        if total == best:
            found.add(path)
    return best, found


class Moving(unittest.TestCase):
    def test_examples(self):
        for ex in data("frames")["examples"]:
            for key in ("literal", "line", "square_same", "square", "greedy"):
                records = [ex[key]] if key in ("literal", "greedy") else ex[key]
                for path, parts, cost, file in records:
                    self.assertEqual(sum(parts), cost)
                    self.assertEqual(
                        frames.decode(bytes.fromhex(file)), bytes(ex["data"])
                    )
            if len(ex["data"]) <= 4:
                for mode, key in ((1, "line"), (2, "square")):
                    cost, found = brute(mode, ex["data"])
                    self.assertEqual(found, {tuple(h) for h, _, _, _ in ex[key]})
                    self.assertEqual(cost, ex[key][0][2])

    def test_every_transition(self):
        for mode in (1, 2):
            rows = data("frames")["modes"][str(mode)]["states"]
            self.assertEqual(len(rows), 16 if mode == 1 else 24)
            for pair, src, w, h in rows:
                for j in range(10):
                    extension = [j] * 256
                    payload = src + list(range(256))
                    file, bits = frames.emit(mode, payload, w + extension)
                    self.assertEqual(sum(bits[: len(w)]), h)
                    self.assertEqual(frames.decode(file), bytes(payload))

    def test_malformed(self):
        a, _b = frames.emit(2, (5, 2, 7), (2, 1, 4))
        for blob in (
            b"",
            b"\x80",
            b"\x80\0",
            b"\x03",
            b"\x04",
            a[:-1],
            a + b"\0",
            frames.header(2, 1) + book.pack("10" + book.gamma(-4)),
        ):
            with self.assertRaises(ValueError):
                frames.decode(blob)

    def test_delay_without_pruning(self):
        # Keep *all* states and count minimizing histories with each initial choice.
        for mode in (1, 2):

            def step(start, x, mode=mode):
                answer = {}
                for (s, first), (p, t) in start.items():
                    for fee, j, z in frames.transitions(mode, s, x):
                        key = z, (j if first is None else first)
                        v, a = answer.get(key, (10**9, 0))
                        if p + fee < v:
                            answer[key] = p + fee, t
                        elif p + fee == v:
                            answer[key] = v, a + t
                return answer

            table = step({(frames.START, None): (0, 1)}, 2)
            for k in range(1, 84):
                table = step(table, 23)
                if k % 4 != 3:
                    continue
                for rank, w in enumerate(frames.ENDINGS):
                    final = table
                    for y in w:
                        final = step(final, y)
                    h = min(p for p, t in final.values())
                    self.assertEqual(h, 6 * k + 22 + int(mode == 1))
                    if mode == 2:
                        self.assertEqual(
                            [(i, c) for (z, i), (p, c) in final.items() if p == h],
                            [(2 - rank, 1)],
                        )

    def test_turn_words(self):
        for n in range(1, 10):
            for word in product((0, 1), repeat=n):
                self.assertEqual(tuple(frames.unranked(frames.ranked(word), n)), word)
