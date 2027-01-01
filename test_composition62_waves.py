"""Calendar certificates, calibration paths, and two physical origins."""

import json
import unittest
from itertools import product
from pathlib import Path

from composition.sixtytwo import waves_field as f
from composition.sixtytwo import waves_seam as s

ROOT = Path(__file__).resolve().parent / "artifacts" / "campaign62"


def data(name):
    return json.loads((ROOT / f"waves_{name}.json").read_text())


class Waves(unittest.TestCase):
    def test_prices(self):
        x = data("prices")
        # Count odd and even moved supports by residue in each shifted arc.
        n = pairs = shared = mids = 0
        for r in range(f.R - 5, f.R + 6):
            w, j = divmod(r, 30)
            cells = ([w, w + 1] if j else [w]) * 8
            n += len(cells)
            pairs += sum(h // 2 for h in cells)
            mids += sum(h % 2 for h in cells)
            shared += 8 * ((30 - j) * (w // 2) + j * ((w + 1) // 2)) - sum(
                h // 2 for h in cells
            )
        self.assertEqual((n, pairs, mids), (168, 43808, 80))
        rank = shared - (2640 - n) - 8
        self.assertEqual(
            x["signed_rank"], [rank + pairs - n, rank, rank + 2 * (pairs - n)]
        )
        self.assertEqual(x["extra_linear"], pairs - n)
        self.assertEqual(
            x["extra_point"], [pairs + n + mids + 25, pairs + n + mids + 9]
        )
        self.assertEqual(
            [b - a for a, b in [x["endpoint"], x["all_fits"], x["nonmidpoint"]]],
            [89, 97, 81],
        )
        (a, b, c), (d, e, g), (p, q, r) = x["pair_code"]
        self.assertEqual(
            abs(a * (e * r - g * q) - b * (d * r - g * p) + c * (d * q - e * p)), 515
        )

    def test_cells(self):
        for r in range(f.R - 5, f.R + 6):
            a, b = f.windows(r, 1), f.windows(r, 2)
            legal = f.legal(r)
            for x, y, z in zip(a, b, legal, strict=True):
                cross = max(x[0], y[0])
                self.assertEqual(bool(z), x.sum() - cross == y.sum() - cross)
        q = data("field")
        d = q["third"]
        self.assertEqual(
            (d["radius"], d["labels"], d["source"]), (15660, 1378080, 6400)
        )
        for c in ["1", "2"]:
            field = d["scores"][c + "/prime/signed"]["gain"]
            gap = d["reversals"][c + "/prime"]["gaps"]
            for i, j in enumerate((None, 8, 9)):
                self.assertAlmostEqual(
                    gap[i], field[3] - (field[j] if j else 0), places=19
                )
        for out in q["joint"].values():
            self.assertEqual(sum(out["degrees"]), 2468)
            for a, b, v in zip(*out["gain"], out["independent"], strict=True):
                self.assertLessEqual(a, b)
                self.assertLessEqual(b, v + 1e-16)

    def test_calendar(self):
        v = data("seam")
        q = {tuple(p): (x, y) for p, x, y in v["joint"]}
        words = [d["word"] for d in v["trials"]]
        self.assertEqual(
            [d["table"][6][1] for d in v["trials"]], [237, 237, 243, 243, 243, 243]
        )
        self.assertEqual([p for p, _ in v["changed"]], [list(s.LATE)])
        for p, (x, y) in q.items():
            self.assertEqual(max(s.end(p, w, x) for w in words), y)
        for a, b in v["arcs"]:
            self.assertLessEqual(q[tuple(a)][1], q[tuple(b)][0])
        self.assertEqual(len(v["witness"]), 60)
        for i, j, t, d, r in v["witness"]:
            seq = s.seq(s.LATE, words[i]) + s.seq(s.B if t else s.LATE, words[j])
            self.assertEqual(s.e.escape(seq, 0), (d, 0, r))
            self.assertLessEqual(d, len(seq))
        self.assertEqual(v["collisions"], [[1], [5]])

    def test_product(self):
        q = data("control")
        u = data("product")
        a, b = u["cuts"]
        self.assertEqual((a[2], a[6], b[2], b[6]), (2, 6, 3, 7))
        self.assertEqual(u["returned"], [[1, 5], [0, 4], [1, 5]])
        cuts = {v: p for p, v in q["menu"]}
        V = {i for i in range(8) if cuts[0] >> i & 1}
        for z in product([a, b], repeat=2):
            Y = V.copy()
            for step in z:
                Y = {step[j] for j in Y}
                self.assertNotEqual(len(Y & V), 2)
        for moves, plan in q["fixed"]:
            words = set()
            for i in range(8):
                log = [i]
                for x in moves:
                    log.append((a if x == "A" else b)[log[-1]])
                words.add(tuple((cuts[v] >> log[t]) & 1 for t, v in plan))
            self.assertEqual(len(words), 8)
        self.assertEqual(q["adaptive"][0], 1)
        self.assertEqual({b[i] for i in V}, set(range(8)) - V)


if __name__ == "__main__":
    unittest.main()
