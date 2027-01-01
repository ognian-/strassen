import json
import unittest
from itertools import combinations
from pathlib import Path

from composition.sixtytwo import pi, turns


def artifact(name):
    return json.loads(
        (
            Path(__file__).parent / "artifacts" / "campaign62" / (name + ".json")
        ).read_text()
    )


def picture(word, x=0):
    values = set()
    seen = set()
    for i in word:
        seen.add(x)
        for t in (1, 2):
            for indices in combinations(
                [j for j in range(5) if j != i and x & (1 << j)], t
            ):
                values ^= {(i, *indices)}
        x ^= 1 << i
    return len(seen), values


class Controls(unittest.TestCase):
    def test_translation(self):
        data = artifact("turns")
        self.assertEqual(data["two"], [208454, 23160])
        for kind in ("shortest", "one_axis_failure"):
            word, triples = data[kind]
            for x in range(32):
                self.assertEqual(
                    picture(word, x), (len(word), set(map(tuple, triples)))
                )
            self.assertEqual(turns.path_check(word), triples)
        self.assertEqual({i for i, j, k in triples}, set(range(4)))

    def test_face(self):
        length, features = picture([1, 0, 1, 2] * 2)
        self.assertEqual(length, 8)
        descending = features ^ picture([0, 2] * 2)[1]
        self.assertIn((0, 1, 2), descending)
        self.assertTrue(all(len(t) == 3 and t[0] < 3 for t in descending))

    def test_torsion(self):
        faces = [
            sorted(t)
            for i in range(5)
            for t in [(i, (i + 1) % 5, 5), (i, (i + 1) % 5, (i + 3) % 5)]
        ]
        graph = [
            [j for j, t in enumerate(faces) if set(e) <= set(t)]
            for f in faces
            for e in combinations(f, 2)
        ]
        self.assertTrue(all(len(edge) == 2 for edge in graph))
        for start in range(10):
            killed = {start}
            for _ in range(9):
                for i, j in graph:
                    if i in killed or j in killed:
                        killed.add(i)
                        killed.add(j)
            self.assertEqual(len(killed), 10)

    def test_price(self):
        data = artifact("pi")
        self.assertEqual(data, pi.run())
        last = 0
        for k, front, back in data["switch_pairs"]:
            self.assertLess(last, float(back[2]))
            self.assertLess(float(back[2]), float(front[2]))
            last = float(front[2])
            for j, (x, y, _) in zip([k, k - 1], [front, back]):
                x, y = float(x), float(y)
                z = x / y
                self.assertAlmostEqual(pi.root(j, y, z), 0, 9)
                self.assertAlmostEqual(pi.balance(k, y, z), 0, 9)
                peak = pi.value(j, y, z)
                for i in range(101):
                    self.assertTrue(
                        -1e-10 <= pi.value(j, y, i / (100 * y)) <= peak + 1e-10
                    )
        self.assertLess(last, 6 / 43)
