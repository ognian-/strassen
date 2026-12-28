"""Connect the high projection exclusions to the integer movement witnesses."""

import json
from pathlib import Path
from unittest import TestCase

from composition.fiftysix import itinerary as it


class Late(TestCase):
    def test_intervals(self):
        p = Path("artifacts/campaign56")
        actual = json.loads((p / "itinerary.json").read_text())["frontier"][-1]
        late = json.loads((p / "outercaps.json").read_text())["eight"]
        self.assertEqual(actual["m"], 8)
        self.assertEqual([x["cap"] for x in late], [8, 9])
        self.assertEqual(
            [x["cap"] for x in actual["runs"] if not x["exclusions"]], [8, 9]
        )
        cases = []
        for w in late:
            row = next(z for z in actual["runs"] if z["cap"] == w["cap"])
            self.assertEqual([z[0] for z in w["exclusions"]], [0, 1])
            for mode, tested, dim, letters, loc, flats, initial in w["exclusions"]:
                self.assertTrue(
                    0 < dim <= row["rank"] and dim <= letters and flats > 1 and loc > 0
                )
                upper = min(
                    [len(row["closed" if mode else "open"]["moves"])]
                    + [
                        len(c["word"])
                        for c in w["candidates"]
                        if c.get("det") == 1 and c["mode"] == mode
                    ]
                )
                self.assertLessEqual(initial, upper)
                if mode:
                    self.assertEqual((tested % 2, upper % 2), (0, 0))
                cases.append((tested + 1 + mode, upper))
        self.assertEqual(cases, [(60, 60), (68, 68), (48, 53), (56, 62)])

    def test_return(self):
        p = Path("artifacts/campaign56")
        info = json.loads((p / "outercaps.json").read_text())["eight"][0]
        self.assertEqual(len(info["candidates"]), 1)
        w = info["candidates"][0]
        self.assertEqual((w["price"], w["det"], w["mode"]), (60, 1, 0))
        choices = set(range(16)) - set(w["periodic"])
        self.assertEqual(sorted(choices), w["cuts"])
        self.assertEqual(
            w["word"], [(i - 1 - min(choices)) % 16 for i in w["periodic"]]
        )
        audit = it.read(8, 8, [w["word"]])
        self.assertEqual(audit["record"], w["record"])
        self.assertEqual(audit["inverse_height"], 3)
        self.assertEqual(sum(v == 0 for v in audit["erase_gcd"]), 20)
        self.assertEqual(len(audit["extra"]), 28)
        a = it.read(8, 8, [w["word"]], closed=True)
        self.assertEqual((len(a["moves"]), a["distance"][-1]), (68, 0))
