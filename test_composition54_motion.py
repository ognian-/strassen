"""Independent enumeration and decoder checks for LIV moving records."""

import json
from itertools import product
from unittest import TestCase

from composition.campaign54 import ARCHIVE
from composition.fiftyfour._motion import ACCESS, MODELS, WIDTHS, histories, table
from composition.fiftyfour._motioncodec import (
    library,
    optimize,
    read,
    trial_access,
    write,
)
from composition.fiftyfour._prioritysets import build
from composition.liv_pilot.frames import G, L, change, record


def spellings(t, data, w, s=0):
    """Deliberately enumerate all widths, names and orientations on two bytes."""
    if not data:
        yield b""
        return
    for k, r in enumerate((1, 2, 4)):
        if w and w != r:
            continue
        if r > len(data):
            if w:
                yield bytes(len(data))
            continue
        for j in range(10):
            for o in range(t.orientations if j else 1):
                prefix = bytes([40 * k + 4 * j + o]) + bytes(r - 1)
                for tail in spellings(t, data[r:], w, t.advance(s, j, o)):
                    yield prefix + tail


class TestMotion(TestCase):
    @classmethod
    def setUpClass(cls):
        path = cls.enterClassContext(build("motion", ("-fPIC", "-shared")))
        cls.lib = library(path)

    def test_pilot(self):
        for mode, m in ((L, "line"), (G, "square")):
            t = table(m)
            for s, state in enumerate(t.states):
                for j in range(10):
                    self.assertEqual(t.states[t.advance(s, j)], change(mode, state, j))
            for x, j in product(range(256), range(10)):
                msg, bill, _ = write(bytes([x]), t, 1, 0, 0, bytes([4 * j]))
                self.assertEqual(sum(bill[3:-1]), len(record(2, x, j)))
                bits = "".join(f"{z:08b}" for z in msg[6:])
                self.assertTrue(bits.startswith(record(2, x, j)))
        self.assertEqual(table("square").transport(), table("square"))
        self.assertEqual(table("square").footprint(), table("line").footprint())
        self.assertEqual(table("matched").size, table("square").size)

    def test_canonical(self):
        for m, w, x in product(MODELS, WIDTHS, (b"\x00\x03", b"\x05\x11")):
            t = table(m)
            scores = []
            for path in spellings(t, x, w):
                msg, bill, _ = write(x, t, w, 0, 0, path)
                self.assertEqual(read(msg), x)
                scores.append((len(msg), sum(bill[3:-1]), path))
            expected = min(scores)
            self.assertEqual(optimize(self.lib, x, t, w, 0, 0), expected)
            self.assertEqual(
                sum(v[0] == expected[0] for v in scores),
                sum(1 for _ in histories(x, t, w, 0, 0, expected[0])),
            )

    def test_alignment(self):
        for m, w, x in product(
            MODELS, WIDTHS, (b"", b"\x00\x02\xff" + bytes(range(255)))
        ):
            t = table(m)
            for d in ACCESS:
                for p in (0, 1, 2) if d else (0, 2, 3):
                    n, bits, path = optimize(self.lib, x, t, w, d, p)
                    msg, ledger, updates = write(x, t, w, d, p, path)
                    self.assertEqual((len(msg), sum(ledger[3:-1])), (n, bits))
                    self.assertEqual(read(msg), x)
                    if p == 2:
                        self.assertEqual(updates[0], updates[1])
                    if d and p == 0:
                        first = self.lib.price(
                            x,
                            len(x),
                            w,
                            d,
                            p,
                            t.pred,
                            t.step,
                            t.size,
                            t.orientations,
                            None,
                        )
                        self.assertEqual(first // 2**35, n - sum(ledger[:3]) // 8)
                    if x and p != 3:
                        query = (0, 63, 64, 255, 256, 257)
                        actual, _ = trial_access(self.lib, t, msg, x, query)
                        if d:
                            self.assertEqual(
                                actual, sum(min(d, len(x) - i // d * d) for i in query)
                            )

    def test_malformed(self):
        t = table("square")
        x = bytes([3]) * 65
        path = optimize(self.lib, x, t, 1, 64, 0)[2]
        msg = write(x, t, 1, 64, 0, path)[0]
        for bad in (
            msg[:5],
            msg[:-1],
            msg + b"\x00",
            msg[:6] + bytes(4) + msg[10:],
            msg[:10] + b"\xff" + msg[11:],
            msg[:5] + b"\x03" + msg[6:],
        ):
            with self.assertRaises(ValueError):
                read(bad)
        for data in (b"\xa1", b"\x80\x00\x00", b"\x80"):
            with self.assertRaises(ValueError):
                read(bytes.fromhex("000000014000") + data)
        with self.assertRaises(ValueError):
            read(bytes.fromhex("000000014300c0"))
        with self.assertRaises(ValueError):
            read(bytes.fromhex("00000001400c00000000a0"))

    def test_padded_ties(self):
        t = table("square")
        self.assertEqual(
            [path[0][1] for n, path in histories(bytes([2]), t, 1, 0, 0, 7)], [1, 2]
        )
        x = b"\xff" * 63 + bytes([9, 7])
        self.assertEqual(
            [
                tuple(z[1] for z in path[-2:])
                for n, path in histories(x, t, 1, 64, 0, 84)
            ],
            [(0, 4), (2, 4)],
        )

    def test_gap(self):
        # Independent shortest-path recursion, retaining full centres and signed jumps.
        t = table("delta")
        proof = json.loads((ARCHIVE / "motionproof.json").read_text())
        self.assertEqual(proof["tables"]["delta"]["horizons"], [9, 60, 60])
        costs = dict.fromkeys(t.states, 0)
        for column in proof["delta"]["prices"]:
            next_costs = {}
            for state in t.states:
                i, z = state
                q = i + z
                while q < 1 or q > 9:
                    q = 2 - q if q < 1 else 18 - q
                next_costs[state] = min(
                    len(record(q, 17, j)) + costs[state if j in (0, i) else (j, j - i)]
                    for j in range(10)
                )
            self.assertEqual([next_costs[s] for s in t.states], column)
            costs = next_costs
        self.assertEqual(costs[1, 1] - costs[7, 4], 14)

    def test_reports(self):
        results = json.loads((ARCHIVE / "motionfiles.json").read_text())
        self.assertEqual(len(results["files"]), 80)
        for k, fees in results["files"].items():
            for d in ACCESS:
                best = min(fees[f"motion_{m}/{d}"][0] for m in MODELS)
                self.assertEqual(fees[f"motion_selector/{d}"], [best, best])
                for m in MODELS:
                    row = results["detail"][k][m][str(d)]
                    self.assertEqual(8 * min(row[:-17]), sum(row[-15:-4]))
                    if d and m != "delta":
                        for carry, drop in zip(row[:-17:3], row[1:-17:3]):
                            self.assertLessEqual(drop, carry)
        for pair in ("0/64", "0/256"):
            self.assertEqual(
                results["strict"][pair], {"3.7.shuffle": [["square"], ["fixed"]]}
            )

    def test_every_boundary(self):
        for d in (64, 256):
            c = 3
            data = bytes([5]) + bytes([17]) * (c * d - 1)
            target = 6 + 3 * c * d // 8 + 1 + 5 * (c - 1)
            for m in MODELS:
                t = table(m)
                for w in WIDTHS:
                    for p in (0, 1, 2):
                        expected = (
                            target if (m, w, p) == ("delta", 1, 0) else target + c - 1
                        )
                        if not p:
                            first = self.lib.price(
                                data,
                                len(data),
                                w,
                                d,
                                p,
                                t.pred,
                                t.step,
                                t.size,
                                t.orientations,
                                None,
                            )
                            length = 6 + 5 * (c - 1) + first // 2**35
                        else:
                            length = optimize(self.lib, data, t, w, d, p)[0]
                        self.assertGreaterEqual(length, expected)
                        if (m, w, p) in (("delta", 1, 0), ("delta", 1, 1)):
                            self.assertEqual(length, expected)

    def test_fixed_margins(self):
        from itertools import combinations
        from math import log2

        from composition.fiftyfour.motionproof import expectation

        for n in range(1, 8):
            for a, b in product(range(n + 1), repeat=2):
                counts = [
                    sum(i < a for i in subset) for subset in combinations(range(n), b)
                ]
                total = sum(x * log2(x) for x in counts if x)
                self.assertAlmostEqual(expectation(n, a, b), total / len(counts))
        proof = json.loads((ARCHIVE / "motionproof.json").read_text())
        files = json.loads((ARCHIVE / "motionfiles.json").read_text())
        for key, row in proof["exploratory"].items():
            for m, (_, observed, _) in row.items():
                self.assertEqual(files["condition"][key][m][-1], observed)
