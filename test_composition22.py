"""Cross-panel regression tests and independent arithmetic controls for XXII."""

import json
import unittest
from functools import lru_cache, reduce
from itertools import permutations
from operator import and_
from pathlib import Path
from tempfile import TemporaryDirectory

from composition import chiral_pilot as ch
from composition.campaign22 import ARCHIVE, PANELS
from composition.nine.matrix import build
from composition.thirteen.matrix import encode, survey, variants
from composition.twentytwo import (
    all_masks,
    comparisons,
    compiler,
    dispatch,
    isomorphisms,
    lifts,
    matrix,
    representations,
    rotations,
    saturation,
    steering,
    transport,
    variations,
    witness,
)


@lru_cache(None)
def read(k):
    return json.loads((ARCHIVE / (k + ".json")).read_text())


class Arithmetic(unittest.TestCase):
    def test_catalogue(self):
        v = read("variations")
        self.assertEqual(len(v["scan"]), 633)
        self.assertEqual(len(v["priced"]), 481)
        self.assertEqual(len(v["remaining"]), 152)
        for f in v["priced"]:
            q = variations.realize(f)
            self.assertEqual(variations.mask(q), f)
            self.assertGreaterEqual(min(q), 0)
        for f in v["remaining"]:
            q = saturation.compact(f, 0)
            self.assertEqual(variations.mask(q), f | 64)
        for v, k in [(v, 1592), (read("saturation"), 360)]:
            for s in v["results"].values():
                self.assertEqual(s["width"], k)
                self.assertEqual(s["kernel"], [])
                self.assertEqual(len({j for i, j, c in s["pivots"] if 0 < c < 1000000007}), k)
                self.assertEqual(len({i for i, j, c in s["pivots"] if i < len(v["rows"])}), k)
        self.assertEqual(89088 + 7265 + 1592 + 360, 14 * 8192 - 16384 + 1)

    def test_power_and_switches(self):
        for a in range(2, 25):
            x, y = 1, 0
            for _ in range(16 * a):
                x, y = a * x + (a * a - 1) * y, x + a * y
            self.assertEqual(
                (x % (16 * a * a), y % (16 * a * a)), saturation.power(a, 16 * a, 16 * a * a)
            )
            self.assertEqual(y % (16 * a * a), 0)
            self.assertEqual((x - 1) % (4 * a), 0)
        self.assertEqual(all_masks.run({}, None), read("all_masks"))

    def test_minor_on_singular_rows(self):
        t = [{1: 2, 2: -2}, {1: 4, 2: -4}, {5: 1}]
        with TemporaryDirectory() as d:
            s = variations.rank(build(d, "rank", Path(variations.__file__).parent), t)
        self.assertEqual(s["increment"], 2)
        self.assertEqual(s["kernel"][0][1], True)
        self.assertEqual(dict(s["kernel"][0][0]), {1: 1, 2: 1})

    def test_signed_transforms(self):
        r = [(2, 7, 5), (11, 4, -3), (12, 1, 1), (3, 2, 7), (0, 1, -1)]
        a = ch.coefficients(4, r)
        direct = ch.upper(a)
        for fn in [representations.walsh, representations.pascal]:
            self.assertEqual(fn(a), direct)
        self.assertEqual(representations.poles(4, r), list(ch.differences(direct)))
        prices = []
        for order in permutations(range(4)):
            price = sum(c for f, u, c in r if u >> next(i for i in order if (f | u) >> i & 1) & 1)
            prices.append((price, order))
        answer = ch.solve(a, 0)
        self.assertEqual((answer["cost"], tuple(answer["order"])), min(prices))
        self.assertEqual(answer["ties"], sum(x == min(prices)[0] for x, o in prices))

    def test_comparison_match(self):
        a = read("representations")
        for mode in [2, 3]:
            q, r = comparisons.population(22182, 16)
            t = comparisons.intervene(comparisons.batch(q + r), mode, 2)
            row = next(
                x
                for x in read("comparisons")
                if (x["seed"], x["n"], x["mode"], x["step"]) == (22022, 16, mode, 2)
            )
            answer = a["edited"][str(mode)]["decision"]
            self.assertEqual(answer, {k: row[k] for k in answer})
            self.assertEqual(comparisons.direct(t, answer["order"]), answer["cost"])
        for k in ["comparisons", "intermediate", "boundary"]:
            for row in read(k):
                self.assertEqual(row["choice"] == "fold", row["cold"][0] <= 256)
                self.assertGreaterEqual(row["greedy"], row["cost"])
        self.assertEqual(a["collision"]["excess"], 1)

    def test_jet_witnesses(self):
        for name, panel in witness.features(ARCHIVE).items():
            r = read("witness")[name]
            self.assertEqual(witness.rank([panel[i][j] for i, j in r["selected"]]), r["pooled"])
            for a, n in zip(panel, r["ranks"], strict=True):
                self.assertEqual(witness.rank(a), n)
            z = r["certificate"]
            sol = list(map(witness.Fraction, z[3]))
            self.assertEqual([witness.dot(x, sol) for x in panel[r["best"]]], z[4])
            self.assertGreater(r["pooled"], max(r["ranks"]))


class Geometry(unittest.TestCase):
    def test_cyclic_graphs(self):
        for k, r in read("transport").items():
            data = transport.instance(k)
            self.assertEqual(len(r["rows"]), 63990)
            self.assertTrue(all(dim < 18 for n, m, dim, *codes in r["rows"]))
            for key, (idx, cert) in r["samples"].items():
                self.assertEqual(
                    json.loads(json.dumps(transport.audit(data, *r["rows"][idx]))), cert
                )
            self.assertEqual(len({(v[0], v[1]) for v in r["rows"]}), len(r["rows"]))

    def test_all_presentations(self):
        a = read("lifts")["products"]["cases"]["no_second"]
        t = lifts.c.bits(lifts.c.SHAPE, a["tensor"])
        recipes = list(lifts.c.minimum_recipes(lifts.c.SHAPE, a["tensor"], 5))
        groups, n = lifts.c.fibres(recipes, t, 2)
        self.assertEqual(sum(n[-1]), 4)
        for _, terms in groups:
            for v in terms:
                s = lifts.c.digit(lifts.c.SHAPE, v, t, precision=2)
                self.assertIsNotNone(s.dual)
                self.assertTrue(s.verify(lifts.c.SHAPE, v, t))
        for panels in read("lifts")["overlaps"].values():
            for p in panels:
                self.assertEqual(p["best"]["bound"], p["best"]["loss"])

    def test_common_trees(self):
        a = read("rotations")
        self.assertEqual(a["totals"][-3:], [162386, 3254, 931960])
        for f in a["faces"]:
            prices = list(map(len, f["paths"]))
            if f["no_common"]:
                self.assertEqual(len(set(prices[:-1])), 1)
                self.assertGreater(prices[-1], prices[0])
            h, p, q, *_ = list(rotations.extra())[f["start"] - 448]
            for i, path in enumerate(f["paths"][:-1]):
                clades = list(rotations.extra())[f["start"] - 448 + i][3]
                reached = {0}
                for x, y, m in path:
                    self.assertIn(x, reached)
                    self.assertIn(m, clades)
                    self.assertIn(x & m, (0, m))
                    self.assertIn(x ^ y, (m, 65535 ^ m))
                    reached.add(y)
                self.assertTrue({p, q, f["terminal"]} <= reached)

    def test_zero_norm(self):
        for grp in read("angles")["groups"].values():
            self.assertEqual(set(grp[-1]), {None})
            self.assertEqual(set(grp[-2]), {"1/9"})
            for v in grp[3]:
                self.assertTrue(0 <= witness.Fraction(v) <= 1)


class Compilation(unittest.TestCase):
    def test_minimum_states(self):
        opts = [(1 << 149) - 1] + read("dispatch")["options"]
        for rate, r in read("fold").items():
            self.assertEqual(
                [r[k]["states"] for k in ["any", "value", "multiplicity", "witness", "executable"]],
                [64, 512, 512, 256, 512],
            )
        a = read("fold")["1"]["any"]
        H = [i for i in range(512) if not i & ~a["ignore"]]
        self.assertEqual(len(a["blockers"]) + len(H), 512)
        for d, x in a["blockers"]:
            self.assertFalse(opts[x] & opts[x ^ d])
        for m in range(512):
            code = sum(a["edits"][j] for j in dispatch.indices(m))
            self.assertTrue(reduce(and_, (opts[m ^ y] for y in H)) >> a["decision"][code] & 1)

    def test_signed_dots(self):
        a = read("compiler")
        self.assertEqual(a["challengers"], [])
        self.assertEqual(a["space"], 216972 * 3546**3)
        for r in a["programs"]:
            self.assertEqual(compiler.live(r), r["peak"])
            self.assertEqual(len(r["path"]), 3)
            L = tuple(range(3, 12))
            R = tuple(range(-5, 4))
            self.assertEqual(
                compiler.p.execute(r, L, R),
                [
                    sum(L[j // 3 * 3 + k] * R[k * 3 + j % 3] for k in range(3))
                    for j in compiler.p.indices(r["mask"])
                ],
            )

    def test_projection_driver(self):
        t = read("matrix")
        self.assertEqual(sum(map(len, t.values())), 2557)
        self.assertEqual(sum(r[1] for l in t.values() for r in l), 0)
        auto = read("automatic")
        self.assertEqual(sum(r[1] for l in auto.values() for r in l), 447)
        for k, r in read("uncapped").items():
            self.assertEqual(r[0], min((x[4], x[0]) for x in auto[k] if x[1])[1])
        k = next(iter(t))
        for name, rows in [("matrix", t), ("automatic", auto), ("deeper", read("deeper"))]:
            m = rows[k][0][0]
            test = survey(name, [(k, [m])], {}, 1, Path(matrix.__file__).parent)
            self.assertEqual([list(map(int, r.split())) for r in test[k]], rows[k][:1])

    def test_distinct_exclusions(self):
        hard = read("uncapped")
        covered = {(k, v[0]) for k, v in hard.items() if v[1]}
        more = {("laderman", row[0]) for row in read("laderman") if row[1]}
        images = read("isomorphisms")
        targets = {(k, m) for h, n, k, m, *_ in images}
        self.assertEqual(len(covered | more | targets), 31)
        self.assertEqual(
            {m for k, m in covered | more | targets if k == "laderman"},
            {r[0] for r in read("matrix")["laderman"]},
        )
        self.assertEqual(json.loads(json.dumps(isomorphisms.run({}, ARCHIVE))), images)
        for h, n, k, m, legs, slots in images:
            self.assertIn((h, n), covered)
            self.assertEqual(sorted(slots), list(range(15)))
            self.assertEqual(sorted(legs), list(range(3)))

    def test_direct_costs(self):
        a = read("steering")
        for host in [*a["dots"], *a["masks"].values()]:
            for key in ["all", "conditioned"]:
                self.assertEqual(host[key]["missed"], sum(len(b) for _, b in host[key]["errors"]))
        self.assertEqual(sum(r["conditioned"]["wrong"] for r in a["dots"][27:]), 0)
        self.assertEqual(sum(r["conditioned"]["wrong"] for r in list(a["masks"].values())[8:]), 56)
        for x, y in zip(read("primes"), read("equal_work"), strict=True):
            keys = ["frozen", "single", "pair", "union"]
            self.assertEqual(y["limit"], min(x["selected"][k]["divisions"] for k in keys))
            for k in keys:
                h, n, carry = y["rows"][k]
                self.assertTrue(h <= x["selected"][k]["hits"] and n <= 512)
                self.assertEqual(n == 512, carry == 0)
        self.assertEqual(sum(y["rows"]["pair"][0] for y in read("equal_work")), 322)

    def test_uncapped_controls(self):
        # A known fourteen-term subwindow of each of the 21 direct
        # exclusions must pass even without the inner branch quota.
        panels = list(read("uncapped").items()) + [("laderman", x) for x in read("laderman")]
        jobs = [(h, [m ^ (1 << (m.bit_length() - 1))]) for h, (m, *_) in panels]
        out = survey("uncapped", jobs, {}, 4, Path(matrix.__file__).parent)
        self.assertEqual(len(panels), 21)
        for h, lines in out.items():
            self.assertEqual(len(lines), sum(k == h for k, _ in jobs))
            for line in lines:
                m, reason, *_ = map(int, line.split())
                self.assertEqual((m.bit_count(), reason), (14, 0))

    def test_ordered_projection(self):
        for name, (k, m, path, expected) in read("steering")["covers"]["examples"].items():
            terms = [
                list(map(int, line.split()))
                for i, line in enumerate(encode(dict(variants())[k]).splitlines())
                if m >> i & 1
            ]
            # Multiply the three bit-linear maps on the full tensor cells.
            z = set()
            for v in terms:
                for leg, u in path:
                    if v[leg] & (u & -u):
                        v[leg] ^= u
                for i in dispatch.indices(v[0]):
                    for j in dispatch.indices(v[1]):
                        for h in dispatch.indices(v[2]):
                            z.symmetric_difference_update([(i, j, h)])
            x = steering.tensor(expected)
            self.assertEqual(
                z,
                {
                    (i, j, h)
                    for i in range(9)
                    for j in range(9)
                    for h in range(9)
                    if x[i] >> (9 * j + h) & 1
                },
            )
        self.assertEqual(sum(r[3] > 0 for rows in read("nine").values() for r in rows), 1317)

    def test_execution(self):
        a = read("execution")
        for r in a["streams"]:
            self.assertLess(r["policies"][1]["total"], r["policies"][0]["total"])
            for v in r["policies"]:
                self.assertEqual(r["training"] + v["probe_nodes"] + v["work"], v["total"])
        for row in read("primes"):
            self.assertEqual(len(row["selected"]["frozen"]["constants"]), 16)
            self.assertTrue(all(x["hits"] <= row["oracle"] for x in row["selected"].values()))

    def test_archive(self):
        self.assertEqual(
            set(PANELS),
            {
                p.stem
                for p in ARCHIVE.glob("*.json")
                if not p.stem.endswith("-seconds") and p.stem != "frontier_pilot"
            },
        )
