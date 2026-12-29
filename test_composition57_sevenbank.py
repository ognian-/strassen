import unittest
from collections import Counter

from composition.fiftyseven import sevenbank as b
from composition.fiftyseven import symfaces as m
from composition.fiftysix.trianglebank import steps
from composition.fortyseven.common import past
from composition.liv_pilot.punctures import cells, conjugacy, necklace, ray_reader


class SevenBank(unittest.TestCase):
    def test_control(self):
        for row, d in zip(past(57, "allfaces"), past(57, "symfaces")):
            self.assertEqual(row["base"][:2], d["base"][1:3])
            self.assertEqual(row["based"]["summary"][:2], d["base"][3:5])
        d = past(57, "symfaces")[-1]
        self.assertEqual(d["multiplicity"], {"6": 9705, "12": 6401409})
        self.assertEqual(
            sum(int(k) * v for k, v in d["multiplicity"].items()), 76875138
        )
        self.assertEqual(d["base"][1:5], [399072960, 76875138, 51837042, 374034864])

    def test_site_maps(self):
        maps = m.site_table(7)
        for tab in maps:
            self.assertEqual(set(tab), set(range(1, 295)))
            for other in maps:
                self.assertIn([other[i - 1] for i in tab], maps)
        a, b0, c = b.banks(7)
        self.assertEqual([len(set(x) - set(y)) for x, y in zip(b0, c)], [5, 1, 0, 1])
        for bank in [a, b0, c]:
            self.assertEqual(
                set.union(*map(set, bank)),
                {i for i, (*_, r, o) in enumerate(cells(7), 1) if r < 7},
            )
            for t in bank:
                self.assertEqual(len(set(t)), 108)

    def test_circuits(self):
        for z in past(57, "sevenbank"):
            n = z["n"]
            P = [t[0] for t in cells(n)]
            for r in z["results"]:
                for w in r["controls"]:
                    e = b.lift(n, w["code"], w["symmetry"])
                    paths = b.circuits(e)
                    self.assertIn(e, paths)
                    self.assertTrue(all(Counter(t) == Counter(e) for t in paths))
                    self.assertEqual(
                        ["".join("END"[i] for i in steps(t)) for t in paths], w["words"]
                    )
                    for p, (x, y) in zip(r["panels"], w["collision"], strict=True):
                        read = ray_reader(n, [P[k - 1] for k in p])
                        if x:
                            i, j = x
                            self.assertNotEqual(paths[i], paths[j])
                            self.assertEqual(read(paths[i]), read(paths[j]))
                        if y:
                            i, j = y
                            self.assertNotEqual(necklace(paths[i]), necklace(paths[j]))
                            self.assertEqual(
                                conjugacy(read(paths[i])), conjugacy(read(paths[j]))
                            )

    def test_archive(self):
        a, b0, c = past(57, "sevenbank")[1]["results"]
        self.assertEqual(c["both"], c["based"])
        self.assertEqual([z["both"]["walks"][-1] for z in [a, b0, c]], [6174, 86, 0])
        self.assertEqual(sum(c["free"]["tables"]), 76875138)
        self.assertEqual(c["single"]["tables"][0] - c["both"]["tables"][0], 828409)
        self.assertEqual(c["free"]["tables"][0] - c["both"]["tables"][0], 620)
        self.assertEqual(c["controls"][0]["required"], [99, 149, 154])
        self.assertTrue(set(c["controls"][0]["required"]) <= set(c["panels"][0]))
        self.assertEqual(c["controls"][0]["first"], [1, 1, 1, 0])


if __name__ == "__main__":
    unittest.main()
