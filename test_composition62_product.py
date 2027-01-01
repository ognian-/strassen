import itertools
import json
import unittest
from collections import Counter
from pathlib import Path

from composition.lxii_hodge.verify import EXC, V, chi, parts
from composition.sixtytwo.product import dim


def read(name):
    return json.loads(
        (Path(__file__).parent / "artifacts/campaign62" / (name + ".json")).read_text()
    )


class MixedSupport(unittest.TestCase):
    def test_degree_ten(self):
        data = read("product")
        q = {chi(a) for a in parts(2)}
        good = Counter()
        self.assertEqual(len(q), 21)
        for e in data["charts"]:
            normal = e["m"] + [0, -sum(e["m"]) % 3]
            face = [
                chi(a)
                for a in parts(2)
                if sum(i * j for i, j in zip(a, normal)) % 3 == 2 * e["r"] % 3
            ]
            self.assertEqual((len(face), dim(face)), (e["weights"], e["dimension"]))
            if e["possible"] and dim(face) == 3:
                good[tuple(sorted(Counter(normal).values()))] += 1
        self.assertEqual(good, {(3, 3): 5, (2, 2, 2): 45})
        self.assertEqual(sum(good.values()), data["candidates"])

    def test_first_peel(self):
        data = read("product")
        terms = [a for a in parts(20) if chi(a) == (1, 1, 2, 2, 2)]
        self.assertEqual((len(terms), data["pairs"][-1]), (630, 0))
        weights = {tuple(x) for t in EXC for x in itertools.permutations(t)}
        self.assertEqual(len(weights), 2880)
        self.assertTrue(V <= weights)
        # Rebuild the first term's potential partners using tuples alone.
        for term in (terms[0], terms[-1]):
            for label in V:
                z = tuple(x + y for x, y in zip(term, label))
                if max(z) > 32:
                    continue
                choices = [
                    t for t in terms if tuple(x - y for x, y in zip(z, t)) in weights
                ]
                self.assertIn(term, choices)
                self.assertEqual(len(choices), len(set(choices)))

    def test_rational(self):
        d = read("rational")
        self.assertEqual(d["whole"], [[462, 462], [126, 0], [21, 0]])
        self.assertEqual(
            d["extra_congruences"],
            {"2": [[0, 61], [145, 1]], "3": [[0, 362], [145, 1]]},
        )
        faces = read("rational_faces")
        self.assertEqual(faces["all"]["pairs"], [462 * 144])
        for name, count in [("one", 3), ("two", 2), ("largest", 1)]:
            self.assertEqual(sum(f["pairs"][-1] == 0 for f in faces[name]), count)
        self.assertEqual(faces["two"][-1]["terms"], 462 - 7)
