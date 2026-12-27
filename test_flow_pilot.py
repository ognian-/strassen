"""Independent checks for the moving-centre supplement."""

import cmath
import json
import math
import unittest
from collections import Counter, defaultdict
from functools import cache
from itertools import accumulate, combinations, pairwise, product

from composition.liv_pilot import flows as f
from composition.liv_pilot import punctures
from composition.liv_pilot.__main__ import BASE, serialized
from composition.route_words import magnus


def walk(count):
    p, v = 0j, 1
    yield p
    for j in range(1, count):
        for _ in range((j + 1) // 2):
            p += v
            yield p
        v *= 1j


def xy(z):
    return int(z.real), int(z.imag)


def steps(w):
    return tuple({1: 1, 3: 1j, 6: -1 - 1j}[i] for i in w)


def power(v, theta):
    return abs(sum(z * cmath.exp(-1j * j * theta) for j, z in enumerate(v))) ** 2


def orbit_trace(word):
    """Traces of full Hermitian adjacency powers, without quaternion arithmetic."""
    t = 1 / math.sqrt(2)
    weights = {
        1: ((0, 1j), (1j, 0)),
        3: ((t, t), (-t, t)),
        6: ((t + 1j * t, 0), (0, t - 1j * t)),
    }
    n = 2 * len(word)
    h = [[0j] * n for _ in range(n)]
    for j, m in enumerate(word):
        for i, k in product(range(2), repeat=2):
            x, y = 2 * j + i, (2 * j + 2 + k) % n
            h[x][y] = weights[m][i][k]
            h[y][x] = h[x][y].conjugate()
    m = [[int(i == j) for i in range(n)] for j in range(n)]
    out = []
    for _ in word:
        m = [[sum(x * y for x, y in zip(row, col)) for col in zip(*h)] for row in m]
        out.append(sum(row[j] for j, row in enumerate(m)))
    return out


class Chart(unittest.TestCase):
    def test_inverse(self):
        points = list(walk(31))[:225]
        for (d, u), (e, v) in product(enumerate(points), repeat=2):
            w = u + v
            r, s = (int(max(abs(z.real), abs(z.imag))) for z in (u, v))
            candidates = f.recover(d + e, r, s, xy(w), int((u.conjugate() * v).imag))
            expected = {(d, e)} if w else {(d, e), (e, d)}
            self.assertEqual(set(candidates), expected)
        # Work across the discontinuity at the bottom right corner.
        for r in (1, 83, 10**20):
            for i in range(4):
                u, v = f.rotate((r, -r), i), f.rotate((-r, 0), i)
                d, e = (f.index(*a) - 1 for a in (u, v))
                self.assertEqual(
                    f.recover(d + e, r, r, f.plus(u, v), f.cross(u, v)), ((d, e),)
                )
        self.assertEqual(f.recover(3, 1, 1, (0, 0), 1), ())

    def test_examples(self):
        u, v = (1, 2, 5), (1, 4, 5)
        for t, sign in ((u, 1), (v, -1)):
            path = f.chart(t)
            self.assertEqual(path[-1], (1, 1))
            self.assertEqual(f.area2(path), sign)
            self.assertEqual(f.area2(f.chart(t, (0, 0))), 1)
        self.assertEqual(f.chart(v, inherit=True)[-1], (0, 2))
        self.assertEqual(f.chart((1, 4, 4, 5), inherit=True)[-1], (0, 2))
        for t, p in [((1, 3, 2), (0, 1)), ((1, 2, 3), (0,)), ((1, 2), (1,))]:
            with self.assertRaises(ValueError):
                f.chart(t, p)

    def test_fixed_probes(self):
        for j, (b, c) in enumerate(((3, 10), (3, 8), (4, 9), (5, 10), (2, 10))):
            a, x = [f.chart((1, i, c)) for i in (b, b + 4)]
            self.assertEqual(f.lags(f.velocities(a)), f.lags(f.velocities(x)))
            self.assertEqual(x, tuple((-u, -v) for u, v in a))
            self.assertEqual(
                [
                    k
                    for k, (i, h) in enumerate(
                        zip(f.observed_winds(a), f.observed_winds(x))
                    )
                    if i != h
                ],
                [j],
            )
        a, b = [f.velocities(f.chart((1, i, 33))) for i in (26, 32)]
        self.assertEqual(f.lags(a), f.lags(b))
        self.assertEqual(f.lags(a), ((14, 0), (2, -3)))
        self.assertGreater(a[0][0] * b[0][0], 0)

    def test_ray(self):
        z = ((0, 0), (1, 0), (1, 1), (0, 1))
        self.assertEqual(f.winding(z, (1, 1)), 1)
        self.assertEqual(f.winding(z[::-1], (1, 1)), -1)
        self.assertEqual(f.winding(z * 4, (1, 1)), 4)
        self.assertEqual(f.winding(z + z[::-1], (1, 1)), 0)
        self.assertEqual(f.winding(z, (-1, 0)), 0)
        self.assertEqual(f.winding(z, (-1, 2)), 0)
        for p in ((0, 0), (1, 0), (2, 1)):
            with self.assertRaises(ValueError):
                f.winding(z, p)


class Schedules(unittest.TestCase):
    def test_placements(self):
        for r in (2, 3, 11):
            for k in range(1, 6):
                seen = defaultdict(set)
                for signs in product((-1, 1), repeat=k):
                    ids, parents, z = f.switches(signs, r)
                    p = (0j,)
                    for j, s in enumerate(signs):
                        x = 2 * r * j
                        p += (x + 1, x + r + s + 1j * r, x + 2 * r - 1, x + 2 * r)
                    self.assertEqual(tuple(map(xy, p)), z)
                    self.assertEqual(len(ids) - 1, len(parents))
                    self.assertEqual(f.area2(z), -2 * k * r * (r - 1))
                    self.assertEqual(
                        [f.winding(z, u) for u in f.punctures(k, r)],
                        [(s - 1) // 2 for s in signs],
                    )
                    corr = f.lags(f.velocities(z))
                    seen[tuple(x for x, y in corr)].add(signs)
                    self.assertEqual(
                        f.read_switches(corr, r),
                        {signs, tuple(-s for s in signs[::-1])},
                    )
                self.assertEqual(
                    len(seen), (2**k + (0 if k % 2 else 2 ** (k // 2))) // 2
                )
        bad = list(corr)
        bad[0] = bad[0][0] + 1, 0
        with self.assertRaises(ValueError):
            f.read_switches(bad, r)

    def test_unpadded(self):
        u, v = json.loads((BASE / "flows.json").read_text())["schedule_census"][
            "first_extra_cyclic_collision"
        ]
        waves = []
        for w in (u, v):
            waves.append([complex(*q) for q in f.velocities(f.switches(w)[2])])
        for j in range(48):
            angle = 2 * math.pi * j / 48
            self.assertAlmostEqual(
                power(waves[0], angle), power(waves[1], angle), places=7
            )
        midpoint = math.pi / 16
        self.assertGreater(
            abs(power(waves[0], midpoint) - power(waves[1], midpoint)), 1
        )

    def test_temporal_area(self):
        for n in range(2, 18):
            v = [complex(*f.point(((11 * j + j * j) % 36) + 1)) for j in range(n)]
            estimate = 0
            for k in range(1, n, 2):
                theta = math.pi * k / n
                estimate += (power(v, theta) - power(v, -theta)) / (
                    2 * n * math.tan(theta / 2)
                )
            self.assertAlmostEqual(
                estimate, f.area2(tuple(map(xy, accumulate(v, initial=0))))
            )
            for j in range(1, n):
                self.assertAlmostEqual(
                    sum(
                        2
                        * math.sin(math.pi * k * j / n)
                        / (n * math.tan(math.pi * k / (2 * n)))
                        for k in range(1, n, 2)
                    ),
                    1,
                )


class Walks(unittest.TestCase):
    def test_cycle(self):
        a, b = (tuple(map(int, s)) for s in ("116631363", "161316633"))
        u, v = orbit_trace(a), orbit_trace(b)
        for i, (r, s) in enumerate(zip(u[:-1], v[:-1]), 1):
            self.assertAlmostEqual(r, s)
            self.assertAlmostEqual(r, 18 * math.comb(i, i // 2) if i % 2 == 0 else 0)
        self.assertAlmostEqual(u[-1], -18)
        self.assertAlmostEqual(v[-1], 18)
        h = f.loops()["nonrotation_pairs"]
        for a, b in h:
            r, s = (orbit_trace(tuple(map(int, w)))[-1] for w in (a, b))
            self.assertAlmostEqual(r, -s)
            self.assertAlmostEqual(abs(r), 18)

    def test_balanced(self):
        powers, edges, joint = Counter(), Counter(), defaultdict(list)
        for w in product((1, 3, 6), repeat=9):
            if w.count(1) != 3 or w.count(3) != 3:
                continue
            v = steps(w)
            p = tuple(accumulate(v, initial=0))
            c = tuple(
                sum(a.conjugate() * b for a, b in zip(v, v[h:])) for h in range(9)
            )
            e = frozenset(Counter(pairwise(p)).items())
            powers[c] += 1
            edges[e] += 1
            joint[c, e].append(w)
        self.assertEqual(Counter(powers.values()), {1: 32, 2: 824})
        self.assertEqual(len(edges), 1076)
        self.assertEqual(Counter(map(len, joint.values())), {1: 1624, 2: 28})
        changes = 0
        for g in joint.values():
            if len(g) == 2:
                p, q = g

                def ee(w):
                    return sum(a == b == 1 for a, b in pairwise(w + w[:1]))

                shifted = any(p[i:] + p[:i] == q for i in range(9))
                self.assertEqual(ee(p) == ee(q), shifted)
                changes += not shifted
        self.assertEqual(changes, 6)

    def test_archive(self):
        self.assertEqual(serialized(f.run()), (BASE / "flows.json").read_text())


class Punctures(unittest.TestCase):
    def test_cells(self):
        for n in range(1, 11):

            def height(x, y):
                return max(abs(x), abs(y), abs(x - y))

            all_cells = set()
            for x, y in product(range(-n, n), repeat=2):
                for i, j in ((1, 0), (0, 1)):
                    if (
                        max(height(x, y), height(x + 1, y + 1), height(x + i, y + j))
                        <= n
                    ):
                        all_cells.add((3 * x + 1 + i, 3 * y + 1 + j))
            marks = list(punctures.cells(n))
            self.assertEqual(len(marks), 6 * n * n)
            self.assertEqual({q for q, *_ in marks}, all_cells)
            self.assertEqual(sum(m[-1] for m in marks), {1: 1, 2: 3}.get(n, 6))

    def test_ordered(self):
        for w in product((1, 2, 3, -1, -2, -3), repeat=4):
            s, k = punctures.ordered(w)
            coeff = magnus(w, 3)
            for i, j in ((0, 1), (0, 2), (1, 2)):
                self.assertEqual(
                    dict(k).get((i + 1, j + 1), 0),
                    coeff.get((i, j), 0) - coeff.get((j, i), 0),
                )
            alt = sum(
                coeff.get(r, 0) - coeff.get(r[::-1], 0)
                for r in ((0, 1, 2), (1, 2, 0), (2, 0, 1))
            )
            self.assertEqual(dict(punctures.third(s, k)).get((1, 2, 3), 0), alt)
            u, v = punctures.ordered(w[1:] + w[:1])
            self.assertEqual(punctures.third(u, v), punctures.third(s, k))

    def test_vertical_cuts(self):
        # Use vertical rays from distinct interior points. The replay uses
        # almost horizontal parallel cuts from unperturbed centroids.
        def normal(w):
            z = []
            for j in w:
                if z and z[-1] == -j:
                    z.pop()
                else:
                    z.append(j)
            return tuple(z)

        def cycle(w):
            z = normal(w)
            while z and z[0] == -z[-1]:
                z = z[1:-1]
            return min((z[t:] + z[:t] for t in range(len(z))), default=())

        marks = list(punctures.cells(3))

        @cache
        def letters(a, b):
            dx, dy = xy(b - a)
            out = []
            if dx:
                for i, ((x, y), *_) in enumerate(marks, 1):
                    t = (100 * x + y - 300 * int(a.real)) * dx
                    if 0 < t < 300 and 300 * int(a.imag) + dy * t > 100 * y:
                        out.append((t, -i * dx))
            return tuple(j for _, j in sorted(out))

        keep = {j for j, (*_, omit) in enumerate(marks, 1) if not omit}
        by_edges = defaultdict(list)
        summary = [set() for _ in range(4)]
        for a in f.balanced(3):
            edges = tuple(pairwise(accumulate(steps(a), initial=0)))
            word = normal(x for u, v in edges for x in letters(u, v))
            by_edges[frozenset(Counter(edges).items())].append(cycle(word))
            w = normal(x for x in word if abs(x) in keep)
            s, k = punctures.ordered(w)
            for seen, data in zip(
                summary, (s, (s, k), (s, punctures.third(s, k)), cycle(w))
            ):
                seen.add(data)
        self.assertEqual(list(map(len, summary)), [1076, 1680, 1216, 1216])
        tested = distinct = 0
        for group in by_edges.values():
            for a, b in combinations(group, 2):
                tested += 1
                if a == b:
                    continue
                distinct += 1
                for i, j in combinations(set(map(abs, a + b)), 2):
                    self.assertEqual(
                        cycle(x for x in a if abs(x) in (i, j)),
                        cycle(x for x in b if abs(x) in (i, j)),
                    )
        self.assertEqual((tested, distinct), (972, 438))

    def test_fourth(self):
        def stats(word):
            t = tuple(d for j in word for d in ((1, 3, 6), (3, 6, 1))[j])
            read = punctures.ray_reader(4, tuple(q for q, *_ in punctures.cells(4)))
            w = read(punctures.spatial(t))
            s, k = punctures.ordered(w)
            return s, k, punctures.third(s, k), w, punctures.conjugacy(w)

        a, b = stats((0, 1, 1, 0)), stats((1, 0, 0, 1))
        self.assertEqual(a[:2], b[:2])
        self.assertNotEqual(a[3], b[3])
        a, b = stats((0, 0, 1, 1)), stats((0, 1, 0, 1))
        self.assertEqual((a[0], a[2]), (b[0], b[2]))
        self.assertNotEqual(a[4], b[4])


if __name__ == "__main__":
    unittest.main()
