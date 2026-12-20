"""Independent checks for the XXIV certificates and the fixed-horizon experiments."""

import unittest
from collections import Counter
from fractions import Fraction
from functools import cache, reduce
from itertools import product
from math import gcd
from operator import and_

from composition.campaign24 import ARCHIVE, PANELS
from composition.six.yields import base
from composition.thirteen.matrix import encode, variants
from composition.twentyfour import family, ledger, paired, targets
from composition.twentyfour.common import get as earlier
from composition.twentythree.compiler import verify
from composition.twentythree.targets import compile_path
from composition.twentytwo.steering import tensor


@cache
def get(name):
    return earlier(name, ARCHIVE)


class Pure(unittest.TestCase):
    def test_exact_corners(self):
        for x in [
            get("square")["balanced"],
            *[get("family")[k] for k in ["five", "seven", "eight"]],
        ]:
            a, b, c, d = x["maps"]
            r, s = x["target"]
            self.assertEqual(len(a), r)
            self.assertEqual(len(c), s)
            for i, j, k, h in product(range(r), range(r), range(s), range(s)):
                z = sum(
                    a[i][u]
                    * b[j][u]
                    * c[k][v]
                    * d[h][v]
                    * (-1) ** (3 - (u | v).bit_count())
                    for u, v in product(range(8), repeat=2)
                )
                self.assertEqual(z, int(i == j and k == h) * x["multiplier"])
        for t in (Fraction(3, 5), Fraction(-7, 4), Fraction(19, 3)):
            x, y, z = family.expression(t)
            v = get("family")["five"]
            for i, j in product(range(3), range(5)):
                s = sum(
                    x[p] * y[q] * (-1) ** ((p & q).bit_count())
                    for p, q in product(range(8), repeat=2)
                    if v["rows"][p][0] == i and v["columns"][q][0] == j
                )
                self.assertEqual(s, z)

    def test_spare_plane(self):
        from composition.twentyfour.slack import classify

        z = get("family")["curve"]
        self.assertEqual(classify(z["coefficients"]), "conic")
        for r, v in get("square")["search"].items():
            for kind, (_, _, f) in v["examples"].items():
                self.assertEqual(classify(f), kind)
            self.assertEqual(v["counts"].get("group", 0), 3 if r == "4" else 0)

    def test_degeneration(self):
        z = get("square")
        for k, r in z["polynomial"].items():
            self.assertEqual(
                [len(x) for x in r],
                [0 if k == "-1" else 2, 12, 12, 4, 0],
            )
            self.assertEqual(bool(r[0]), k != "-1")
            for t in range(-2, 3):

                def v(c):
                    return c if isinstance(c, int) else c[0] + t * c[1]

                for out in product(range(3), range(3), range(4), range(4)):
                    a, b, c, d = [m[j] for m, j in zip(z["maps"], out)]
                    calc = sum(
                        int(k) ** (2 - (x | y).bit_count())
                        * v(a[x])
                        * v(b[2 * x + e])
                        * v(c[y])
                        * v(d[2 * y + e])
                        for x, y, e in product(range(4), range(4), range(2))
                    )
                    self.assertEqual(
                        calc,
                        sum(
                            w * t**i
                            for i, g in enumerate(r)
                            for pos, w in g
                            if tuple(pos) == out
                        ),
                    )

    def test_seeds(self):
        for r in get("signed")["cases"]:
            e = r["n"] * r["c"]
            self.assertEqual(r["peak"], 6)
            self.assertEqual(r["signs"], len(r["nonzero"]) ** r["n"] + 1)
            bound = Fraction(1, 2**e)
            self.assertLessEqual(max(abs(Fraction(v)) for i, v in r["low"]), bound)
            for q in r["records"]:
                b = q["bill"]
                self.assertEqual(b["terms"], len(q["levels"]) * r["signs"])
                self.assertEqual(b["emits"], b["accumulate"])
                self.assertLessEqual(Fraction(q["error"]), 2 * bound)
                self.assertLessEqual(Fraction(q["reverse"]), bound)
            # Directly evaluate the pre-spike tensor from the signed seeds.
            vals = Counter()
            for ds, w in r["seeds"]:
                for i, x in w.items():
                    vals[int(i)] += x * Fraction(2) ** sum(ds)
            low = dict((i, Fraction(x)) for i, x in r["low"])
            diag = {48 * i + 16 * i + 5 * j for i in range(3) for j in range(4)}
            for index in product(range(144), repeat=r["n"]):
                pos = 0
                x = 1
                for j in index:
                    pos = 144 * pos + j
                    x *= vals[j]
                self.assertEqual(int(set(index) <= diag) - x, low.get(pos, 0))

    def test_boundary(self):
        z = get("grid")
        self.assertEqual(len(set(tuple(r["values"]) for r in z["rows"])), 6)
        for r in z["rows"]:
            self.assertEqual(r["ranks"], [16, 4, 16, 4])
            self.assertEqual(sum(r["values"]), 144)
            self.assertEqual(len(r["actions"]), 8)


class Decisions(unittest.TestCase):
    def test_single_edit(self):
        for mode, d in get("representations").items():
            self.assertEqual(d["profiles"][-1][1:3], [1, 1335])
            for q in d["record"]:
                t = Fraction(q["t"])
                totals = [
                    min(a * t.denominator + b * t.numerator for a, b in lines)
                    for lines in d["rays"]
                ]
                self.assertEqual(totals, [u[0] for u in q["individual"]])
                self.assertEqual(q["joint"][0] - sum(totals), q["gap"])
                self.assertEqual(q["gap"] > 0, t == 1)
        z = get("common_order")
        for m, gap in [("2", 32), ("3", 1882)]:
            v = z["models"][m]
            self.assertEqual(v["rows"][-2][2], v["rows"][-2][3])
            self.assertEqual(v["rows"][-1][-1], gap)
            self.assertEqual(v["rows"][-1][2][1][:7], v["rows"][-1][3][1][:7])

    def test_literal_histories(self):
        from composition.twentyfour.representations import row
        from composition.twentythree.representations import batch, price

        r = get("common_order")["compact"]
        rows = [row(i) for i in range(256)] + [r["extra"]]
        for side in range(2):
            xs = [rows[i] for i in range(256) if i.bit_count() % 2 == side]
            xs += [rows[i] for i, count in r["base"] for _ in range(count)]
            self.assertEqual(len(xs), 532)
            self.assertEqual(sum(max(1, x.bit_length()) for a in xs for x in a), 704661)
            for step in (0, 1):
                if step:
                    xs.append(rows[r["insertion"]])
                d = batch(xs)
                for m, gap in ((2, 43318), (3, 519)):
                    x = r["results"][str(m)][step]
                    self.assertEqual(x[2][0] - x[0][0] - x[1][0], gap * step)
                    for i in (side, 2):
                        y = price(d, m, dict.fromkeys(range(len(xs)), 1), x[i][1])
                        self.assertEqual(
                            y,
                            x[side][0]
                            if i == side
                            else x[side][0] + gap * step * int(side == m - 2),
                        )

    def test_locality(self):
        from composition.residuals import constraints

        r = get("variations")
        self.assertEqual(r["ordinary"] + len(r["selected"]), 1952)
        self.assertEqual(r["repeated"], [232, 128])
        for a, w in zip(
            (z for z in r["selected"] if z[1] == 1), r["literal"], strict=True
        ):
            self.assertEqual(
                sum(1 << j for j, x in enumerate(constraints(w)) if x), a[0]
            )
        for _, x, s in r["powers"]:
            self.assertEqual(s, [16 * x])
        self.assertEqual([v["increment"] for v in r["minors"]], [360, 360])

    def test_prediction(self):
        rows = get("comparisons")["records"]
        self.assertEqual(len(rows), 96)
        for r in rows:
            self.assertEqual(r["cold"][1], r["pred"]["edges"])
            self.assertEqual(r["warm"][1], r["pred"]["recompute"])
            self.assertLessEqual(r["warm"][1], r["cold"][1])

    def test_price_disclosures(self):
        d = get("dispatch")
        self.assertEqual(d["questions"], [4, 2])
        for cells in (d["cells"], *[[[k] for k in row] for row in zip(*d["cells"])]):
            # Independent shortest path over all interval endpoints.
            dist = [0] + [100] * len(cells)
            for i, opts in enumerate(cells):
                z = opts
                for j in range(i, len(cells)):
                    z = [a & b for a, b in zip(z, cells[j])]
                    if not all(z):
                        break
                    dist[j + 1] = min(dist[j + 1], dist[i] + 1)
            if len(cells[0]) > 1:
                self.assertEqual(dist[-1], 11)
            else:
                self.assertLessEqual(dist[-1], 3)
        for m, seq in enumerate(d["request"]):
            self.assertEqual(seq[0][0], 0)
            for i, j, u in seq:
                self.assertEqual(reduce(and_, (t[m] for t in d["cells"][i:j])), u)

    def test_all_future_edits(self):
        d = get("dispatch")
        for k, options in [
            ("partial", [r[2] for r in d["global_groups"]]),
            ("complete", d["cells"]),
        ]:
            z = get("fold")[k]
            self.assertEqual(sum(z["pairs"].values()), 512 * 511 // 2)
            for (ids, depth), (valid, edges) in zip(
                z["states"]["groups"], z["states"]["transitions"], strict=True
            ):
                self.assertEqual(sum(edges.values()), 512 * 9)
                self.assertEqual(
                    valid,
                    sum(
                        1 << edit
                        for edit in range(512)
                        if all(
                            reduce(and_, (r[i | edit] for i in ids)) for r in options
                        )
                    ),
                )
            for depth, (x, y, mask, h) in z["witness"].items():
                self.assertFalse(options[h][x | mask] & options[h][y | mask])
                for s in range(512):
                    if s.bit_count() < int(depth):
                        self.assertTrue(all(r[x | s] & r[y | s] for r in options))
        self.assertEqual(get("fold")["previous"]["joint"], 60)

    def test_solver(self):
        z = get("compiler")
        self.assertEqual(len(z["records"]), 41472)
        for _, p in z["front"]:
            verify(p)
        for m, original, v, best, i, n, scores in z["controls"]:
            self.assertEqual([original, v, best], [588, 575, 570])
            self.assertEqual(best, scores[i])
            self.assertEqual(
                v, min(32 * x[6] + x[7] for x in z["records"] if x[0] == m)
            )
            self.assertEqual(n, sum(y > v for y in scores))
        for r in get("steering")["hosts"].values():
            self.assertEqual(
                sum(v - b for _, _, i, v, j, b in r["misses"]), r["counts"]["regret"]
            )


class Motion(unittest.TestCase):
    def test_inverse(self):
        for k, r in get("paired").items():
            for old, t in zip(earlier("lifts")["cuts"][k], r, strict=True):
                z = old["best"]
                for frame, (rank, charges, _, det) in zip(z["frames"], t, strict=True):
                    self.assertEqual(len(charges), 17 - rank)
                    self.assertEqual(gcd(6, det), 1)
                    self.assertTrue(all(frame[j] >> i & 1 for j, i in charges))
                    A = [[(x & y).bit_count() for y in frame] for x in z["projection"]]
                    self.assertEqual(paired.rank3(A), rank)
        tower = get("lifts")["products"]
        self.assertEqual(
            [z["counts"][-1] for z in tower["186"][1][3:6]], [4096, 4096, 2048]
        )
        self.assertTrue(all(not z["counts"][2] for z in tower["61"][1]))

    def test_defects(self):
        from composition.twentyfour.transport import outside

        for defects in [[[1, 2], [4]], [[2, 4], [1, 8], [6]], [[1, 4, 8], [13, 15]]]:
            direct = sum(
                (x & 9).bit_count() % 2 == 0
                and all(
                    any((x & v).bit_count() % 2 for v in group) for group in defects
                )
                for x in range(16)
            )
            self.assertEqual(outside(4, 9, defects), direct)
        z = get("transport")
        self.assertEqual(sum(r["previous"]["collapse"] for r in z.values()), 244)
        self.assertEqual(sum(len(r["restarts"]) for r in z.values()), 52)
        self.assertEqual(
            {(b[0][1], b[0][2]) for r in z.values() for _, __, b in r["restarts"]},
            {(17, 0)},
        )

    def test_tied_paths(self):
        costs = Counter()
        for f, base0, streams in zip(
            get("rotations"),
            earlier("rotations"),
            get("boxes")["rotation"],
            strict=True,
        ):
            self.assertEqual(f["common"], f["k"] + 1)
            costs[f["values"]["cost"], f["wire"]["cost"]] += 1
            keep = []
            for g, paths, idx, stat in zip(
                base0["graphs"],
                f["programs"],
                f["wire"]["example"],
                streams["corners"],
                strict=True,
            ):
                self.assertEqual(sum(n for j, n, *_ in paths), f["wire"]["total"])
                self.assertEqual(stat[2], f["wire"]["total"])
                self.assertEqual(stat[3]["windows"], (f["k"] + 7) * stat[2])
                _, _, y, x, m = next(r for r in paths if r[0] == idx)
                _, _, out = compile_path(g, list(zip(x, y, m)))
                self.assertTrue({base0["p"], base0["q"], f["z"]} <= out.keys())
                z = {0: ()}
                for i, j, u in zip(x, y, m):
                    z[j] = (z[i], i, j, u)
                keep.append(set(z.values()))
            self.assertEqual(
                sum(len(v - keep[i - 1]) for i, v in enumerate(keep)), f["wire"]["cost"]
            )
        self.assertEqual(costs, {(2, 10): 8, (12, 24): 4, (14, 24): 4})
        self.assertEqual(sum(r["wire"]["total"] for r in get("rotations")), 17824528)

    def test_addresses(self):
        z = get("targets")
        self.assertEqual([len(z["records"]), len(z["dictionary"])], [264, 24])
        for a, b, p, d, inv, _, _ in z["records"]:
            self.assertEqual(targets.code(a ^ b, p), d)
            for x in (0, 1, 599, 1440, 2449):
                self.assertEqual(targets.apply(inv, targets.apply(d, x)), x)
        for q in z["dictionary"]:
            self.assertEqual(
                {targets.apply(q, i) for i in range(2450)}, set(range(2450))
            )

    def test_cones(self):
        for tag, data in get("angles").items():
            self.assertEqual(data["train"]["pairs"], earlier("angles")[tag]["pairs"])
            new = data["hold"]
            self.assertEqual(sum(new["labels"].values()), 2450 * len(new["graphs"]))
            self.assertFalse(
                {tuple(a[3]) for a in new["graphs"]}
                & {tuple(t[3]) for t in data["train"]["graphs"]}
            )
            self.assertEqual(new["zero_control"], sum(n for _, n in new["rule"]))
            shapes = data["uneven"]
            self.assertEqual(len(shapes["graphs"]), 12)
            self.assertEqual(sum(shapes["labels"].values()), 12 * 2450)
            self.assertEqual(shapes["zero_control"], sum(n for _, n in shapes["rule"]))
            seen = {
                tuple(g)
                for case in ("train", "hold")
                for r in data[case]["graphs"]
                for g in r[3:5]
            }
            for _, _, _, left, right in shapes["graphs"]:
                for g in (left, right):
                    self.assertNotIn(tuple(g), seen)
                    self.assertTrue({0x700, 0xF800} <= set(g))
                self.assertEqual(len(set(left) ^ set(right)), 2)

    def test_walsh_ties(self):
        from composition.twentyfour.boxes import circuits, samples, wires

        programs = circuits()
        for k, n, b in get("boxes")["walsh"]:
            seq = wires(programs[k])
            self.assertEqual(len(seq), n)
            self.assertEqual(samples(seq), (b["ties"], b["score"], b["winners"]))
            self.assertLess(b["ring_adds"], b["direct_adds"])


class Prospective(unittest.TestCase):
    def test_probe_schedule(self):
        x = get("execution")
        for k, s in x["policies"].items():
            self.assertEqual(s, earlier("execution")["policies"][k])
            for t, record in zip(x["streams"], x["results"][k], strict=True):
                a, b = t["switches"]
                charged = sum(sum(t["batches"][j][:2]) for j in s)
                running = 0
                for i, row in enumerate(t["batches"]):
                    p = max((j for j in s if j <= i), default=-1)
                    running += row[2 + int(p >= 0 and t["batches"][p][4])]
                missed = sum(
                    not any(i <= j < h for j in s) for i, h in [(a, b), (b, 24)]
                )
                self.assertEqual(record[0], charged + running + t["training"])
                self.assertEqual(record[-1], missed)

    def test_divisions(self):
        for q in get("primes"):
            pay = {v: (c, h) for v, c, h in q["prices"]}
            bs = [base(q["degree"], q["start"] + i) for i in range(32)]
            self.assertEqual(
                q["policy"], ["union", 0] if q["degree"] == 4 else ["frozen", 2]
            )
            for d in q["selected"].values():
                c = d["constants"]
                for seq, r in zip(
                    (
                        [pay[b + x] for b in bs for x in c],
                        [pay[b + x] for b in bs for x in reversed(c)],
                        [pay[b + x] for x in c for b in bs],
                    ),
                    d["charged"],
                ):
                    hits, n, partial, cost, left = r
                    self.assertEqual([cost, hits], list(map(sum, zip(*seq[:n]))))
                    self.assertEqual(cost + partial + left, q["limit"])
                    self.assertTrue(n == len(seq) or partial < seq[n][0])


class Archive(unittest.TestCase):
    def test_complete(self):
        self.assertEqual(len(PANELS), len(set(PANELS)))
        for p in PANELS:
            self.assertTrue((ARCHIVE / (p + ".json")).stat().st_size > 5)
            self.assertGreater(get(p + "-seconds")["total"], 0)

    def test_population(self):
        q = get("ledger")
        self.assertEqual(q["total8"] + q["open8"], 2557)
        self.assertEqual(q["new8"], 169 + len(q["transfers"]))
        self.assertEqual(q["open9"] + q["new9"], 5928150)
        self.assertEqual(ledger.run({}, ARCHIVE)["open9"], q["open9"])
        for k, t in get("nine").items():
            prev = {r[0] for r in earlier("nine")[k]}
            self.assertFalse(prev.intersection(r[0] for r in t))
            self.assertLessEqual(max(Counter(r[1] for r in t).values(), default=0), 64)
        for k, h in variants():
            if k not in q["examples"]:
                continue
            m, path, rows = q["examples"][k]
            t = [
                list(map(int, s.split()))
                for i, s in enumerate(encode(h).splitlines())
                if m >> i & 1
            ]
            for leg, u in path:
                for r in t:
                    if r[leg] & (u & -u):
                        r[leg] ^= u
            self.assertEqual(tensor(t), tensor(rows))
            self.assertLessEqual(len(rows), 12)

    def test_every_outside(self):
        for panel, d in get("check").items():
            for k, rows0 in d.items():
                for t, r in zip(rows0, get(panel)[k], strict=True):
                    m, n, hit, branches, trials = t
                    self.assertEqual(m, r[0])
                    self.assertEqual(hit, branches)
                    self.assertEqual(2 * hit, (n + 1) * r[1])
                    self.assertTrue(all((u & r[4]).bit_count() % 2 == 0 for u in r[9:]))
                    self.assertGreaterEqual(trials, hit)
