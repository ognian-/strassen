"""Small fixed and contingent offset distinction controls."""

from itertools import product
from unittest import TestCase

from composition.fiftyfour.common import past
from composition.fiftysix.nocolumn import WIDTH, adapt, partition, separate


class Zero(TestCase):
    def test_control(self):
        rows = {
            i: tuple(t) + (None,) * (WIDTH - 3)
            for i, t in enumerate([(0, 2, 4), (0, 3, 4), (1, 3, 5), (1, 3, 6)])
        }
        self.assertEqual(adapt(rows, [0, 1, 2])["old"], [0, 1, 2])
        cube = {
            i: q + (None,) * (WIDTH - 3)
            for i, q in enumerate(product((0, 1), repeat=3))
        }
        self.assertFalse(adapt(cube, [0, 1, 2])["possible"])
        self.assertEqual(separate(cube, [0] * WIDTH)[0]["minimum"], 3)
        cube[8] = cube[0]
        self.assertEqual(partition(cube, None), [[0, 8]])

    def test_archive(self):
        v = past(56, "nocolumn")
        self.assertEqual(sum(m * k for m, k in v["classes"]), 2092)
        q = v["joint"][0]
        self.assertEqual(
            q["storage"], (2092 * 208 + 13) * q["minimum"] + 193 * q["exceptions"]
        )
        self.assertEqual(q["minimum"], len(q["addresses"]))
        self.assertEqual(v["extra"], (max(m for m, k in v["classes"]) - 1).bit_length())
        self.assertEqual(
            v["lost_pairs"], sum(m * (m - 1) * k // 2 for m, k in v["classes"])
        )
        self.assertLessEqual(v["lost_pairs"], v["bank_pairs"])
        self.assertLessEqual(v["solo"][0], q["minimum"])
        self.assertEqual(v["solo"][3][-1][1:], [0, 0])
        self.assertEqual(v["joint"][1][-1][1:], [0, 0])

    def test_payload(self):
        from base64 import b85decode
        from collections import Counter
        from json import loads
        from zlib import decompress

        data = past(56, "nocolumn")
        t = loads(decompress(b85decode("".join(data["payload"]))))
        raw = [v for a, b, v in t["rows"]]
        self.assertEqual(len(raw), 2092)
        self.assertEqual(sum(map(len, raw)), 655420)
        self.assertTrue(all(v == sorted(v) for v in raw))
        self.assertEqual(max(map(len, raw)), WIDTH)
        labels = Counter(tuple(x) for x in raw)
        self.assertEqual(Counter(labels.values()), dict(data["classes"]))
        for J in (data["solo"][1], data["joint"][0]["addresses"]):
            proj = {tuple(x[i] if i < len(x) else None for i in J) for x in labels}
            self.assertEqual(len(proj), len(labels))
        self.assertTrue(all(any(x >> i & 1 for i in J) for x in t["fixed"]))
        self.assertEqual(sum(t["ties"][i] for i in J), data["joint"][0]["exceptions"])

    def test_mask_lower(self):
        from base64 import b85decode
        from json import loads
        from zlib import decompress

        from pysat.card import CardEnc
        from pysat.solvers import Cadical195

        d = past(56, "nocolumn")
        charges = loads(decompress(b85decode("".join(d["payload"]))))["ties"]
        joint = d["joint"][0]
        for k, e, M in [
            (d["solo"][0], 0, d["solo_masks"]),
            (joint["minimum"], joint["exceptions"], joint["masks"]),
        ]:
            active = [i + 1 for i in range(WIDTH) if any(x >> i & 1 for x in M)]
            hits = [[j for j in active if m >> (j - 1) & 1] for m in M]
            for tied in range(1 + bool(e)):
                hard = CardEnc.atmost(active, k - 1 + tied, top_id=WIDTH)
                with Cadical195(bootstrap_with=hits + hard.clauses) as s:
                    if tied:
                        index = max(WIDTH, hard.nv)
                        flags = []
                        for i in active:
                            for _ in range(charges[i - 1]):
                                index += 1
                                flags.append(index)
                                s.add_clause([-i, index])
                        s.append_formula(
                            CardEnc.atmost(flags, e - 1, top_id=index).clauses
                        )
                    self.assertFalse(s.solve())
