"""Independent controls for the eight XXII digit, path and incidence lines."""

import json
import unittest
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from math import comb, prod
from random import Random

from composition.campaign22 import ARCHIVE
from composition.ten.digits import BASES, extract, route
from composition.twelve import union as u
from composition.twentytwo import digits, exchange, paths, rdic


def load(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


def degree(matrix):
    # Independent row reduction, always normalizing the last nonzero column.
    a = [list(row) for row in matrix]
    n = 0
    for j in reversed(range(9)):
        i = next((h for h in range(n, 9) if a[h][j] % 7), None)
        if i is None:
            continue
        a[i], a[n] = a[n], a[i]
        p = pow(a[n][j], -1, 7)
        for t in range(n + 1, 9):
            a[t] = [(x - a[t][j] * p * y) % 7 for x, y in zip(a[t], a[n])]
        n += 1
    return n


def shear_rank(t, u0, v):
    # Enumerate paths through three noisy shears instead of multiplying matrices.
    errors = []
    for x, y in product(range(3), repeat=2):
        paths = {(x, y): 1}
        for (a, b, dead), sign in zip((t, u0, v), (1, -1, 1)):
            scale = pow((1 + a) * (1 + b), -1, 7)
            dest = Counter()
            for (p, q), value in paths.items():
                for step in (0, 1) if a else (0,):
                    for step2 in (0, 1) if b else (0,):
                        move = step + step2
                        if sign == 1:
                            dest[p, (q + p + move) % 3] += value * scale
                        else:
                            dest[(p - q + move) % 3, q] += value * scale
            paths = {} if dead else dest
        errors.append(
            [
                (paths.get(((-i) % 3, j), 0) - int((i, j) == (y, x))) % 7
                for i, j in product(range(3), repeat=2)
            ]
        )
    return degree(errors)


class DigitChecks(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.f = load("faces")

    def test_graph(self):
        graphs = extract(self.f["charts"])
        self.assertEqual(len(graphs), 10)
        for c in self.f["complexes"]:
            n = c["centre"]
            graph = graphs[n]
            self.assertEqual(len(c["edits"]) + c["inert"], c["distinct"])
            self.assertEqual(len(c["loops"]), c["distinct"] - len(graph))
            for z, h in graph.items():
                self.assertEqual(len({x for pair in h for x in pair}), 2 * len(h))
                self.assertTrue(all(x + y == n + z for x, y in h))
            for m, (count, iso, (r, _, _), *_) in enumerate(c["masks"]):
                selected = {b for i, b in enumerate(BASES) if m >> i & 1}
                sizes = [sum(bool(s & selected) for s in h.values()) for h in graph.values()]
                self.assertEqual(
                    (count, r, iso),
                    (
                        sum(sizes),
                        sum(max(0, x - 1) for x in sizes),
                        2 * c["distinct"] - len(graph) - sum(sizes),
                    ),
                )

    def test_carry_and_orientation(self):
        for c in self.f["charts"]:
            n, b = c["centre"], c["base"]
            for row in c["examples"].values():
                verts, labels, h, k, _, masks = row[6:12]
                self.assertEqual(
                    h,
                    [
                        sum((-1) ** (t & i).bit_count() * x for i, x in enumerate(labels))
                        for t in range(4)
                    ],
                )
                self.assertEqual((n, b), tuple(row[:2]))
                for i, (l, r) in enumerate(((0, 1), (1, 3), (0, 2), (2, 3))):
                    x, y = verts[l], verts[r]
                    v = y - x

                    def carry(p, x=x, y=y, v=v):
                        return y // p - x // p - (1 if v >= 0 else -1) * (abs(v) // p)

                    self.assertEqual(
                        masks[i], sum((1 << j) * carry(k ** (j + 1)) for j in range(32))
                    )
        self.assertEqual(self.f["totals"]["squares"], 95370)

    def test_suffix(self):
        for b in self.f["blocks"]:
            for base, power, pairs in b["charts"]:
                self.assertEqual(sum(power), 4096 * b["primes"])
                self.assertEqual(sum(pairs), b["primes"] ** 2)
                self.assertEqual(pairs[0], b["primes"])
                for bit in (1, 2, len(power) - 1):
                    self.assertEqual(
                        4096 * pairs[bit],
                        sum(
                            x
                            * prod(
                                -1 if h >> i & 1 else base - 1 for i in range(12) if bit >> i & 1
                            )
                            for h, x in enumerate(power)
                        ),
                    )

    def test_changed_lifts(self):
        # Exhaust the fresh 4^10 lift domain by comparing both five-coordinate halves.
        fresh = self.f["sample"]
        columns = [
            [x - y for x, y in zip(route(n, a, z), route(n, b, z))]
            for n, a, z, b, _ in fresh["loops"]
        ]
        self.assertEqual(len(columns), 10)
        rows = list(zip(*columns))

        def split(skip, sign):
            for x in product(range(4), repeat=5):
                p = sum((c & 1) << (skip + i) for i, c in enumerate(x))
                yield (
                    p,
                    tuple(
                        tuple(
                            sign * sum(a * b for a, b in zip(x, r[skip:])) % 4
                            for r in rows[i : i + 32]
                            if any(r)
                        )
                        for i in range(0, 192, 32)
                    ),
                )

        right = list(split(5, -1))
        ok = [0] * 64
        for a, x in split(0, 1):
            for b, y in right:
                s = sum((v == w) << i for i, (v, w) in enumerate(zip(x, y)))
                ok[s] |= 1 << (a | b)
        for i in range(6):
            for m in range(64):
                ok[m] |= ok[m | 1 << i]
        gap = []
        for m, v in enumerate(ok):
            allowed = ok[0]
            for i in range(6):
                if m >> i & 1:
                    allowed &= ok[1 << i]
            gap.append(allowed.bit_count() - v.bit_count())
        self.assertEqual(
            fresh["error"],
            [
                sum((-1) ** j.bit_count() * x for j, x in enumerate(gap) if j & m == j)
                for m in range(64)
            ],
        )

    def test_quadratic_minimum(self):
        menu = self.f["menu"]
        for n, orbits, total, bad, *_ in menu["search"]:
            self.assertEqual(total, comb(16, n))
            self.assertEqual(
                orbits,
                sum(
                    sum(x.bit_count() for x in q) == n
                    for q in product(range(16), repeat=4)
                    if tuple(sorted(q)) == q
                ),
            )
            self.assertEqual(bad, 168 if n == 10 else 0)
        self.assertEqual(len(menu["bases"]), 10)
        # Reconstruct the residuals with the block formula and direct characters.
        bits = [i for i, b in enumerate(menu["control"]["bases"]) if b in menu["bases"]]

        def e(m):
            j = sum(1 << b for i, b in enumerate(bits) if m >> i & 1)
            f, g = [prod(t[(j >> (4 * k)) & 15] for k in range(4)) for t in menu["block"]]
            return (f - g) << 25

        a, b, z = menu["masks"]
        self.assertEqual(e(a), e(b))
        self.assertNotEqual(e(a | z), e(b | z))
        delta = [e(m | a) - e(m | b) for m in range(1024)]
        modes = [
            sum((-1) ** (i & m).bit_count() * x for i, x in enumerate(delta)) for m in range(1024)
        ]
        self.assertEqual(
            [(i, x) for i, x in enumerate(modes) if x], [(i, v - w) for i, v, w in menu["modes"]]
        )
        self.assertTrue(all(i.bit_count() == 3 for i, x in enumerate(modes) if x))

    def test_all_ten_chart_witnesses(self):
        f, g = self.f["menu"]["block"]
        menus = set()
        for i, j in combinations(range(4), 2):
            fixed = (14 << (4 * i)) | (14 << (4 * j))
            first = (1 << (4 * i)) | (1 << (4 * j))
            for a, b in combinations([k for k in range(16) if k // 4 not in (i, j)], 2):
                full = fixed | first | (1 << a) | (1 << b)
                menus.add(full)
                active = first | (1 << a) | (1 << b)
                s = active
                while True:
                    sign = (-1) ** (s & first).bit_count()
                    for pre, spare in [(a, b), (b, a)]:
                        m = fixed | (1 << pre) | s
                        self.assertEqual(prod(f[m >> (4 * l) & 15] for l in range(4)), 0)
                        self.assertEqual(
                            prod(g[m >> (4 * l) & 15] for l in range(4)),
                            4 * (6 + 2 * (-1) ** ((s >> spare) & 1)) * sign,
                        )
                    if not s:
                        break
                    s = (s - 1) & active
        self.assertEqual(len(menus), 168)

    def test_six_base_mass(self):
        d = load("digits")
        classes = load("../campaign21/digits")["classes"]
        weights = {k: v for k, b, v, *_ in classes}
        self.assertEqual(sum(t[3] for t in d["transitions"]), comb(40, 6) + 60000)
        self.assertEqual(
            sum(t[4] for t in d["transitions"]) + d["repeated"] + d["unseen_distinct_mass"],
            d["actual"],
        )
        self.assertEqual(len(d["strict"]), 7)
        self.assertEqual(sum(prod(weights[i] for i in w) for w, _, _ in d["strict"]), 502)
        for loops, f in digits.old.controls():
            obs = {}
            for _, base, expected in d["strict"]:
                result = []
                for axes in [base, *combinations(base, 5)]:
                    stack = []
                    for b in (*BASES, *axes):
                        if b not in obs:
                            obs[b] = u.observe(loops, b)
                        stack += obs[b]
                    # Independent membership modulo two. For level two check
                    # the integer division flag on the unreduced rows as well.
                    spans = u.flags(u.reduce_flags(stack, depth=2))
                    result.append(
                        next(
                            j
                            for j, group in enumerate(spans, 1)
                            if len(u.basis(group + [f])) == len(group)
                        )
                    )
                self.assertEqual(result, expected)

    def test_restored(self):
        r = load("rdic")
        observations = rdic.dataset()
        self.assertEqual(list(observations), list(map(tuple, r["keys"])))
        data = list(observations.values())
        for record in r["records"]:
            d = record["depth"]
            supports = []
            for s, k, proof in record["proofs"]:
                self.assertEqual(sum(1 << i for i, x in proof), s)
                for j in range(46):
                    self.assertEqual(
                        sum(data[i][j] * x for i, x in proof) % (1 << k),
                        (1 << (k - 1)) * ((20 >> j) & 1),
                    )
                supports.append(s)
            for x in supports:
                self.assertEqual(sum(x & y == y for y in supports), 1)
            self.assertEqual(1 << len(record["addresses"]), record["edit_states"])
            self.assertEqual(sum(x for _, x in record["lost_by"]), record["losses"])
            for kind, v, w, _, m, i, j in record["transitions"]:
                self.assertEqual(i == j, kind == "undo")
                t = m ^ (1 << i)
                for panel, expected in ((t, v), (t | (1 << j), w)):
                    raw = [r for l, r in enumerate(data) if panel >> l & 1]
                    self.assertEqual(digits.old.arrival(raw, 20), expected)
            self.assertIn(d, (2, 3))

    def test_price_after_address_loss(self):
        # A separate replay of the priced flags, restricted to the three addresses
        # shared by every nonliteral support through depth three.
        loops = next(c["loops"] for c in u.charts() if c["centre"] == 3085553)
        rows = {b: u.observe(loops, b) for b in (*BASES, *u.EXTRA)}
        n = len(loops)

        @cache
        def cuts(labels, drop, direct):
            panel = [[v for i, v in enumerate(rows[b]) if (b, i) != drop] for b in labels]
            if direct:
                return u.flags(u.reduce_flags([v for group in panel for v in group]))
            columns = [u.flags(u.reduce_flags(raw)) for raw in panel]
            return [u.basis([v for group in block for v in group]) for block in zip(*columns)]

        def price(left, right):
            norms = sum(
                (2 * j + 1) * (n - len(v)) for flag in (left, right) for j, v in enumerate(flag)
            )
            return norms - 2 * sum(n - len(u.basis(x + y)) for x in left for y in right)

        for drop, actual, projected in [
            (None, 17347, 18315),
            ((2, 15), 17721, 18477),
            ((2, 16), 19073, 20097),
            ((10, 4), 17347, 18315),
        ]:
            for direct, first, second in [(True, actual, 18043), (False, projected, 18171)]:
                scores = {
                    (i, j): sum(
                        len(rows[h])
                        * price(cuts((i, h), drop, direct), cuts((j, h, b), drop, direct))
                        for h, b in product(u.EXTRA[:6], u.EXTRA[6:])
                    )
                    for i, j in permutations(BASES, 2)
                }
                self.assertEqual((scores[2, 4], scores[4, 16]), (first, second))
                self.assertEqual(
                    [pair for pair, z in scores.items() if z == min(scores.values())],
                    [(2, 4) if first < second else (4, 16)],
                )

    def test_packed_solver(self):
        rng = Random(2291)
        for _ in range(32):
            rows = [[rng.randrange(-7, 8) for j in range(5)] for i in range(5)]
            solver = rdic.Eliminate(rows)
            m = rng.randrange(32)
            piv, _ = solver.triangular(m)
            for d in (1, 2, 3):
                ok, _w = solver.solve(m, piv, d)
                subgroup = {
                    tuple(
                        (sum(a * b for a, b in zip(coeffs, col))) % (1 << d) for col in zip(*rows)
                    )
                    for coeffs in product(*(range(1 << d) if m >> i & 1 else [0] for i in range(5)))
                }
                self.assertEqual(ok, (0, 0, 1 << (d - 1), 0, 1 << (d - 1)) in subgroup)

    def test_exchange(self):
        for a, b, c in product([(0, 0, 0), (0, 1, 0), (1, 0, 0), (1, 1, 0), (0, 0, 1)], repeat=3):
            self.assertEqual(shear_rank(a, b, c), exchange.exchanged(a, b, c))
        d = load("exchange")
        for p in (d["fresh"], d["pilot"]):
            for rec in p["cases"].values():
                kinds = {tuple(t): n for *t, n in rec["types"]}
                self.assertEqual(sum(kinds.values()), 64)
                self.assertEqual(
                    rec["exchange"],
                    [
                        sum(shear_rank(t, t, t) * n for t, n in kinds.items()),
                        sum(
                            shear_rank(a, b, c) * kinds[a] * kinds[b] * kinds[c]
                            for a, b, c in product(kinds, repeat=3)
                        ),
                    ],
                )
                self.assertLessEqual(max(rec["error"][:2]), 9 * rec["corrected"])

    def test_paths_and_markings(self):
        r = load("paths")
        self.assertEqual(len(r["source"]), 14)
        self.assertEqual([q["generator"] for q in r["source"]], list(range(1, 15)))
        self.assertEqual(r["source"][0]["path"], [29, 0, 1, 15, 29])
        for item in r["digits"]:
            p, q = item["forward"], item["inverse"]
            self.assertEqual(len(item["gluing"]), 14)
            # P and Q also act on ordered words, prior to abelianization.
            for i, v in enumerate(q, 1):
                self.assertEqual(paths.replace(v, p), (i,))
            for w, new in zip(item["old_kernel"], item["moved"]):
                self.assertEqual(paths.replace(w, q), tuple(new))
            self.assertFalse(paths.flow(item["raw_untouched"]))
            self.assertTrue(item["raw_untouched"])
            for b in BASES:
                old = u.observe(item["old"], b)
                new = u.observe(item["new"], b)
                for v, r0 in zip(old, new, strict=True):
                    self.assertEqual(
                        r0, tuple(sum(v[i - 1] * x for i, x in paths.flow(w).items()) for w in p)
                    )
            self.assertEqual(len(item["stale"]), 10 if item["centre"] == 294001 else 14)

    def test_rotation_paths(self):
        r = load("paths")
        for stage in r["stages"]:
            k, kind = stage["width"], stage["shape"]
            attached = [
                w for width, loop, w in r["faces"] if width <= k and (not kind or len(loop) == kind)
            ]
            self.assertEqual(len(attached), stage["attached"])
            # Independent binary reduction as a lower bound for rational rank.
            v = [sum(1 << (abs(j) - 1) for j in w) for w in attached]
            self.assertGreaterEqual(859 - len(u.basis(v)), stage["rank"])
            for n, joined, both, *rest in stage["glued"]:
                digits0 = next(x for x in r["digits"] if x["centre"] == n)
                self.assertEqual(joined, stage["rank"] + len(digits0["old"]) - 14)
                self.assertLessEqual(both, joined)
            if kind == 0 and 4 <= k <= 7:
                touched = {abs(j) for w in attached for j in w}
                self.assertTrue([1] in attached or [-1] in attached)
                self.assertTrue({442, 445}.isdisjoint(touched))
                # e445 is harmonic under either single transposition. The full
                # three-step prefix sends it to the attached coordinate e1.
                v = 445
                for a, b in r["controls"]:
                    self.assertNotIn({a: b, b: a}.get(445, 445), touched)
                    v = {a: b, b: a}.get(v, v)
                self.assertEqual(v, 1)
                self.assertEqual(stage["rotation_leak"], [[1, 1, 1], [1, 1, 2]])
        self.assertEqual([s["rank"] for s in r["stages"] if s["width"] == 8], [70, 364, 0])
        mark = r["stages"][-2]
        self.assertEqual(mark["pair"]["flow"], [])
        self.assertEqual(mark["pair"]["reduced"], [442, 445, -442, -445])
        self.assertEqual(
            mark["triple"]["terms"],
            [[[441, 441, 444], 1], [[441, 444, 441], -2], [[444, 441, 441], 1]],
        )

    def test_incidence(self):
        d = load("union")
        self.assertEqual(len(d["records"]), 240)
        self.assertEqual(d["counts"]["queries"], 61440)
        cases = d["cases"]
        for c, w, extra, raw, results in cases:
            data = bytes.fromhex(raw)
            self.assertEqual(len(data), 6 * 256)
            for j, (diag, first, true, err, neg, pos, viol) in enumerate(results):
                terms = [
                    (-1) ** m.bit_count() * ((1 << (w - a)) - (1 << (w - b)))
                    for m, (a, b) in enumerate(zip(data[j::6], data[3 + j :: 6]))
                ]
                self.assertEqual(sum(terms), err)
                self.assertEqual(
                    diag,
                    [sum(x for m, x in enumerate(terms) if m.bit_count() == k) for k in range(9)],
                )
                self.assertEqual(
                    sum((-1) ** m.bit_count() * (1 << (w - z)) for m, z in enumerate(data[j::6])),
                    (1 << w) - true,
                )
                if first:
                    self.assertEqual(
                        min(m.bit_count() for m, x in enumerate(terms) if x),
                        first[0][0].bit_count(),
                    )
                if j == 0:
                    self.assertEqual((err, neg, pos, viol), (0, 0, 0, 0))
        for i, ids, size, *rest in d["records"][::20]:
            charts = []
            for idx in ids:
                _c, w, (_x, _y), raw, _ = cases[idx]
                data = bytes.fromhex(raw)
                for j in range(3):
                    a, b = data[j::6], data[3 + j :: 6]
                    charts.append(
                        u.zeta(
                            [
                                (-1) ** m.bit_count() * ((1 << (w - p)) - (1 << (w - q)))
                                for m, (p, q) in enumerate(zip(a, b))
                            ]
                        )
                    )
            # Literal futures compare all resulting vectors on selected clients.
            vals = list(zip(*charts))
            self.assertEqual(
                len({tuple(vals[m | s] for s in range(256)) for m in range(256)}), size[0]
            )
            variable = sum(any(vals[m] != vals[m | 1 << j] for m in range(256)) for j in range(8))
            self.assertEqual(1 << variable, size[1])


if __name__ == "__main__":
    unittest.main()
