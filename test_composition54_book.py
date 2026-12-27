"""Independent LIV forward dictionary, tie, replay and pricing checks."""

import json
from itertools import product
from math import comb
from unittest import TestCase

import numpy as np

from composition.campaign54 import ARCHIVE
from composition.fiftyfour._bookcodec import (
    Cursor,
    Fit,
    Reader,
    aligned,
    bits,
    book,
    canonical,
    codes,
    correction,
    fit,
    index,
    joint,
    training,
    values,
)
from composition.fiftyfour._booksearch import (
    accelerator,
    optimize,
    random_reads,
    ties,
    write,
)
from composition.fiftyfour.bookprices import layers, orientations


def unpack(r):
    for k in (1, 2, 3):
        size = comb(31 + k, k)
        if r < size:
            break
        r -= size
    out = []
    for j in range(k, 0, -1):
        a = j - 1
        while comb(a + 1, j) <= r:
            a += 1
        out.append(a - j + 2)
        r -= comb(a, j)
    return tuple(reversed(out))


def panels(n):
    for v in range(1 << n):
        if not (v & (v >> 1)):
            yield tuple(i for i in range(n) if (v >> i) & 1)


def gains(w):
    f = (0, 0, *w, 0, 0)
    return {
        (sum(2 * f[i + 1] + f[i + 2] for i in S), sum(2 * f[i + 1] + f[i] for i in S))
        for S in panels(len(w) + 2)
    }


class TestBook(TestCase):
    def test_all_codes(self):
        for j, (_, t) in enumerate(book()):
            self.assertEqual(t, unpack(joint(t)))
            self.assertEqual(values(13)[j], 1 + joint(t))
        for row in range(1, 16):
            seen = set()
            for word, _, _ in codes(row):
                r = Cursor(aligned(word + "1"))
                seen.add(r.symbol(*index(row)))
                self.assertEqual(r.get(1), 1)
                r.end()
            self.assertEqual(len(seen), 32 if row == 15 else 6544)

    def test_fields(self):
        model = Fit((), (-1, 0, 1), (2, 2, 2, 2))
        for e in range(3):
            for d in (
                -(2**32) + 1,
                -2248091,
                -10,
                -1,
                0,
                1,
                2,
                3,
                7,
                10,
                2248091,
                2**32 - 1,
            ):
                s = correction(e, canonical(model.named, model.depths), d)
                r = Cursor(aligned(s))
                if e == 2:
                    v = (-1, 0, 1, None)[r.get(2)]
                    if v is None:
                        v = r.ordinary(False)
                else:
                    v = 0 if e == 1 and not r.get(1) else r.ordinary(e == 1)
                self.assertEqual(v, d)
                r.end()

    def test_malformed(self):
        def message(mode, s, row=2, n=1, setup=b""):
            return n.to_bytes(4) + bytes((row, mode)) + setup + aligned(s)

        word = codes(2)[0][0]
        big = codes(2)[-1][0]
        self.assertEqual(
            Reader(message(0, "1" + big + correction(0, {}, -2248091))).decode(), b"\0"
        )
        a = message(0, "000000001")
        self.assertEqual(Reader(a).decode(), b"\1")
        invalid = [
            a + b"\0",
            a[:-1],
            a[:3],
            a[:-1] + b"\x81",
            a[:4] + b"\0" + a[5:],
            message(36, ""),
            message(0, "0" * 9, n=0),
            message(0, "", row=16),
            message(0, "1" + big + "1"),
            message(0, "1" + word + correction(0, {}, -3)),
            message(0, "1" + word + "0" * 48),
            message(0, "1" + "0" * 18, row=1),
            message(3, "0" * 40),
            message(0, "0" * 40, row=15, setup=b"\0" * 52),
            message(12, "0" * 600, n=65, setup=b"\0" * 4),
            message(12, "0" * 600, n=65, setup=b"\xff" * 4),
            message(12, "0" * 600, n=65, setup=b"\0\0\0\x01"),
            message(8, "0" * 100, setup=b"\xff"),
            message(8, "0" * 16, setup=aligned(bits(2, 6) + "0" * 32 + "000010" * 3)),
            message(
                8,
                "1" + word + "11",
                setup=aligned(bits(1, 6) + "0" * 16 + "000001" * 2),
            ),
        ]
        for data in invalid:
            with self.subTest(data=data), self.assertRaises(ValueError):
                Reader(data).decode()

    def test_ledger(self):
        d = json.loads((ARCHIVE / "bookfiles.json").read_text())
        p = json.loads((ARCHIVE / "bookprices.json").read_text())
        self.assertEqual((len(d["audit"]), len(d["files"])), (160, 80))
        for case, q in d["audit"].items():
            for method, r in q["rows"].items():
                name, stride = method.split("/")
                if name == "Book":
                    continue
                totals = r[18:30]
                raw = r[30:42]
                j = min(range(12), key=lambda j: (totals[j], raw[j], j))
                self.assertEqual(r[0] % 12, j)
                self.assertEqual(sum(r[4:18]), 8 * totals[j])
                self.assertEqual(raw[j], 8 * totals[j] - r[7] - r[17])
                self.assertEqual(
                    r[1], sum(1 << i for i, n in enumerate(totals) if n == min(totals))
                )
                if stride != "0" or case not in d["files"]:
                    continue
                # Independent weighted translations recover all 3,600 aligned trials.
                h = p["weighted"][case]
                g = case.split(".")[1]
                model = d["models"][g].get(name, d["models"][g]["M1"])
                for e, index_in_row in enumerate((1, 4, 10)):
                    saving = h["rows"][name][index_in_row]
                    head = (
                        48
                        + 13 * len(model[0])
                        + (12 + 22 * len(model[1]) if e == 2 else 0)
                    )
                    self.assertEqual(
                        raw[4 * e + 1],
                        head + 17 * h["words"] - saving + 8 * (q["replay"]["0"][0] % 2),
                    )

    def test_orientation(self):
        self.assertEqual([layers(t, 1) for t in range(1, 8)], [1, 2, 2, 4, 4, 8, 8])
        for a, b, c in product(range(5), repeat=3):
            L = gains((a, b, c))
            best = max(2 * a + b + 2 * c, a + 2 * b + c)
            self.assertIn((best, best), L)
            self.assertEqual(max(max(z) for z in L), best)
        L = gains((1, 0, 2, 3))
        self.assertEqual({z for z in L if sum(z) == 18}, {(9, 9), (8, 10)})
        D = {(0, 0)}
        for k in range(1, 6):
            D = {(x + a, y + b) for x, y in D for a, b in L}
            self.assertEqual(
                min(max(9 * k - x, 10 * k - y) for x, y in D), (k + 1) // 2
            )
            v = np.zeros(128, dtype=np.int64)
            for i in range(k):
                v[2 + 7 * i : 6 + 7 * i] = (1, 0, 2, 3)
            self.assertEqual(orientations(v)[4:9:2], [9 * k, 10 * k, 18 * k])

    def test_nearest(self):
        v = {x: len(s) for x, (s, _, _) in zip(values(4), codes(4), strict=True)}
        excess = [
            x
            for x in range(65536)
            if x not in v and v.get(x - 1) == 13 and v.get(x + 1) == 12
        ]
        self.assertEqual((len(excess), excess[0]), (59, 317))
        p = json.loads((ARCHIVE / "bookprices.json").read_text())
        a, b, _ = p["census"]["M2joint"]
        self.assertEqual((a["nearest"], b["nearest"]), ([59, 59], [0, 0]))

    def test_solver(self):
        src = b"\0\0\0\0\xff\xff\xff\xff\x00\x02\x01\x3d\x02\x03\x12"
        freq = tuple(training(src).items())
        with accelerator() as lib:
            for row in (1, 4, 8, 15):
                model = fit(freq, row)
                V = values(row, model.learned)
                table = canonical(model.named, model.depths)
                for e in range(3):
                    q = optimize(lib, src, row, e, model)
                    for i, j in product((0, 4, 8, 10), (0, 1, 2)):
                        x = int.from_bytes(src[i : i + (1 << j)])
                        offers = [(1 + (8 << j), -1, -1, -1)]
                        for k, v in enumerate(V):
                            b = (
                                1
                                + len(codes(row)[k][0])
                                + len(correction(e, table, x - v))
                            )
                            offers.append((b, abs(x - v), v, k))
                        price, _, _, slot = min(offers)
                        self.assertEqual(
                            list(q.choices[i, j, :3]),
                            [slot, price, sum(t[0] == price for t in offers)],
                        )
            # All widths, tails, model fields and restart regimes.
            for src in (b"", b"\0", bytes(range(256)) + b"\0\1\xff"):
                for row in (7, 15):
                    for e in range(3):
                        q = optimize(lib, src, row, e, fit(freq, row))
                        for s, w in product(range(3), range(4)):
                            data, _bill = write(src, q, s, w)
                            r = Reader(data)
                            self.assertEqual(r.decode(), src)
                            if src:
                                positions = (0, len(src) // 2, len(src) - 1, 0)
                                out = bytes(src[i] for i in positions)
                                self.assertEqual(
                                    bytes(r.access(i) for i in positions), out
                                )
                                self.assertEqual(
                                    random_reads(lib, data, r, positions)[1], out
                                )
            # Check every mixed parse on two bytes, including byte-only ties.
            src = b"\x02\x03"
            model = Fit(tuple(range(32)), (), (0,))
            q = optimize(lib, src, 15, 0, model)

            def choices(data):
                x = int.from_bytes(data)
                lead = "11" if len(data) == 1 else "10"
                yield lead + "0" + bits(x, 8 * len(data))
                for i, v in enumerate(values(15, model.learned)):
                    yield lead + "1" + bits(i, 5) + correction(0, {}, x - v)

            C = set(choices(src)) | {
                a + b for a in choices(src[:1]) for b in choices(src[1:])
            }
            best = min(map(len, C))
            for rounded in (False, True):
                limit = best + ((-best) % 8 if rounded else 0)
                self.assertEqual(
                    set(ties(src, q, 0, 3, rounded=rounded)),
                    {s for s in C if len(s) <= limit},
                )
            self.assertTrue(any(best < len(s) <= best + (-best) % 8 for s in C))
