"""Independent finite checks for the six XXVII arithmetic panels."""

from collections import Counter
from itertools import combinations, combinations_with_replacement
from math import comb, factorial
from unittest import TestCase

from composition.campaign27 import ARCHIVE
from composition.twentyseven.common import get, XXV
from composition.twentyseven import clocks, fox, phase
from test_composition25_math import det


def panel(key):
    return get(key, ARCHIVE)


class Arithmetic(TestCase):
    def test_interacting_wires(self):
        report = panel("wires")
        q = report["search"]
        self.assertEqual(report["prior"], [2791, 625659])
        self.assertEqual(sum(r[1] for r in q["records"]), comb(43, 10))
        self.assertEqual([r[-1] for r in q["records"]], [0] * 9 + [15, 170])
        hist = Counter()
        for hit, row in zip(q["hits"], report["replay"]["rows"], strict=True):
            n, *mult = hit[:9]
            terms = [q["types"][i] for i in hit[9:]]
            t = [1]
            e = []
            for j, (c, r) in enumerate(terms + [[18, 17]] * 8):
                out = [0] * (len(t) + 2)
                for k, v in enumerate(t):
                    out[k] += v
                    out[k + 1] += (r - 1) * v
                    out[k + 2] += (c - r) * v
                t = out
                if j >= len(terms) - 1:
                    e.insert(0, sum(t) - 2 * sum(t[: j + 2]))
            self.assertTrue(all(v < 0 for v in e[2:]))
            margin = e[0] + sum(mult) * e[1]
            self.assertEqual(row[0], margin)
            bounds = []
            for k in mult:
                delta = sum(mult) - k
                bounds.extend(
                    [
                        e[0] + e[1] * delta,
                        e[0] + k * e[1] + delta * max(0, e[1] + k * e[2]),
                    ]
                )
            self.assertEqual(max(bounds), row[1])
            self.assertLessEqual(row[1], 0)
            # Four pair costs exceed the margin. A triple needs all
            # three pairs, so check the cheapest possible triple too.
            costs = sorted(-e[2] * a * b for a, b in combinations(mult, 2))
            self.assertGreaterEqual(sum(costs[:4]), margin)
            self.assertGreaterEqual(
                sum(costs[:3]) - e[3] * mult[0] * mult[1] * mult[2], margin
            )
            margins = [
                [margin - sum(u) for u in combinations(costs, j) if sum(u) < margin]
                for j in range(4)
            ]
            self.assertEqual([len(a) for a in margins if a], row[2])
            self.assertEqual(min(min(a) for a in margins if a), row[3])
            hist.update(dict(enumerate(row[2], 9)))
        self.assertEqual(list(hist.values()), [185, 1216, 2920, 3237])
        self.assertEqual(sum(hist.values()), 7558)
        self.assertEqual(report["counts"], [[k, hist[k]] for k in hist])

    def test_mixed_types(self):
        p = panel("wires")["mixed"]
        self.assertEqual(p["failures"], [])
        self.assertEqual(p["accepted"], [4578658, 603680])
        menu = p["types"]
        choices = combinations_with_replacement(range(len(menu)), 8)
        self.assertEqual(
            [tuple(q[:8]) for q in p["rows"]],
            [u for u in choices if len({menu[j][0] for j in u}) > 1],
        )
        self.assertEqual([sum(r[k] for r in p["rows"]) for k in [8, 9]], p["accepted"])
        self.assertLess(64**8 * 134 * 162**7, 2**127)
        self.assertLess(8 * 2**42 * 64**11, 2**113)
        for h in p["rows"][::4211]:
            for side in [0, 7]:
                for mask in range(1 - int(side == 7), 128 - int(side == 7)):
                    g = [menu[j] for j in h[:8]]
                    d = g.pop(side)[0]
                    t = [1, -d]
                    for i, (e, u, k) in enumerate(g):
                        t = (
                            [0] + t + [0]
                            if mask >> i & 1
                            else [
                                a + u * b + e * c
                                for a, b, c in zip(
                                    t + [0, 0], [0] + t + [0], [0, 0] + t
                                )
                            ]
                        )
                    self.assertTrue(
                        all(
                            a >= 0 or (side == 7 and i == 6)
                            for i, a in enumerate(t[:7])
                        )
                    )
                    self.assertTrue(
                        all(
                            a <= 0 or (side == 0 and i == 8)
                            for i, a in enumerate(t[8:], 8)
                        )
                    )

    def test_retained_addresses(self):
        report = panel("recovery")
        cases = report["cases"]
        self.assertEqual(report["special"], [10, 11, 14, 15, 26, 27, 30, 31])
        self.assertEqual(report["masks"], 239)
        self.assertEqual(
            [(i, len(x)) for i, x in report["charts"]],
            [(0, 1720), (3, 36), (12, 36), (21, 8)],
        )
        self.assertEqual(len(cases), 63)

        def price(mask):
            a = max([0] + [5 + (j & 1) for j in [0, 1, 4, 5] if mask >> j & 1])
            b = max([0] + [5 + (j & 1) for j in [2, 3, 4, 5] if mask >> j & 1])
            n = 6 * (a + b)
            return [n, {30: 4, 36: 4, 60: 6, 66: 6, 72: 7}[n], 2, 1]

        def bill(parts):
            return list(map(max, zip(*(price(i) for i in parts if i))))

        for w in cases:
            m = w["mask"]
            self.assertEqual(w["XY"], price(m))
            self.assertEqual(w["XZ"], price(m))
            self.assertEqual(w["YZ"], bill([m & 51, m & 12]))
            self.assertEqual(w["X_fused"], [price(m)[0], 2, 2, 1])
            self.assertEqual(w["certificate"] & m, w["certificate"])
            self.assertEqual(price(w["certificate"])[1], price(m)[1])
            self.assertEqual(
                [a[0] for a in w["physical_min"]], [a[0] for a in w["all_min"]]
            )
            for i, left, right in w["all"]:
                self.assertEqual(left[0], bill([m ^ i, i]))
                self.assertEqual(
                    right[0], bill([v & j for v in (m ^ i, i) for j in (12, 51)])
                )
        install = report["installation"]
        self.assertEqual(install["clique"], [1, 3, 4])
        self.assertTrue(all(install["optimal"]))
        self.assertEqual(min(map(len, install["missed"])), 4)
        self.assertEqual(
            [i for i, z in enumerate(install["missed"]) if len(z) == 4], [3, 28]
        )

    def test_bad_clock(self):
        p = panel("clocks")
        self.assertEqual(p["legacy"], [3, 20, 15])
        self.assertEqual(p["minimum"], [3, 2, 6])
        self.assertEqual(p["linear"], [5, 1, 5])
        self.assertEqual(p["double_repetition"][0], 8)
        raw = get("clocks", XXV)
        for (ids, bound), (_, q, *_) in zip(
            p["kernels"], raw["compressed"]["five"], strict=True
        ):
            a, b, c, d, e, f = [s[0] for s in q]
            value = det([[2 * a, b, c], [b, 2 * d, e], [c, e, 2 * f]])
            self.assertGreater(bound[0] * bound[1], 0)
            self.assertTrue(bound[0] <= value <= bound[1])
        for name, group in p["panels"].items():
            total = Counter()
            for item in group:
                arr = item["channels"]
                proofs = item["proofs"]
                self.assertEqual(
                    [tuple(z[0]) for z in proofs],
                    list(combinations(range(len(arr)), 2)),
                )
                t = Counter()
                mat = [
                    [x[0] for x in clocks.quadratic(raw, entry)]
                    for entry in arr + [[0, 0]]
                ]
                for h, (pair, rank, gap, pivots) in enumerate(proofs):
                    remaining = {r[0] for j, r in enumerate(arr) if j not in pair}
                    if name.startswith("four"):
                        remaining.add(0)
                    self.assertEqual(rank, 9 if len(remaining) == 5 else 10)
                    self.assertGreater(gap, 0)
                    self.assertEqual(len(pivots), rank)
                    survivors = [row for i, row in enumerate(mat) if i not in pair]
                    if not name.startswith("four"):
                        survivors.pop()
                    self.assertEqual(len({x for x, y in pivots}), rank)
                    if h in [0, len(proofs) - 1]:
                        self.assertNotEqual(
                            det(
                                [
                                    [survivors[i][j] for _, j in pivots]
                                    for i, _ in pivots
                                ]
                            ),
                            0,
                        )
                    t[rank] += 1
                self.assertEqual([t[9], t[10]], item["ranks"])
                total.update(t)
            self.assertEqual([len(group), total[9], total[10]], p["summary"][name])

    def test_signed_fox_root_coverage(self):
        p = panel("fox")
        self.assertEqual(p["legacy"], [20, 94])
        self.assertEqual((p["rank"], p["independent"], p["repeated"]), (18, 3, 2))
        self.assertEqual(p["disjoint"], [[8, 12, -1], [10, 12, -1]])
        pairs = {(*z, s) for z in combinations(range(21), 2) for s in (1, -1)}
        seeds = {tuple(a[:3]): a[3:] for a in fox.read("fox_roots.txt")}
        q = get("fox", XXV)
        h, k = [v["plane"] for v in q["planes"][:2]]
        for a, b, s, i in p["reduced"]:
            pairs.remove((a, b, s))
            if i is None:
                self.assertEqual((a, b, s), (17, 18, 1))
            else:
                self.assertEqual({a, b}, {i, 19})
        for item in p["collisions"]:
            key = tuple(item["pair"])
            pairs.remove(key)
            sample = seeds.pop(key)
            free, u = sample[:14], sample[14:]
            self.assertTrue(all(0 <= j < 18 for j in free))
            a, b = fox.old.mv(u, h), fox.old.mv(u[9:], k)
            t = item["shift"]
            v = [x * fox.A + t * y for x, y in zip(u[3:9], b)]
            z = [x * fox.A + t * y for x, y in zip(u[12:], a)]
            self.assertTrue(min(a + b + v + z) >= item["lower"] > 0)
            vals = []
            for m, n in p["order"]:
                terms = {(m - 1, n - 1), (n - 1, m - 1)}
                vals.append(sum(a[i] * v[j] - b[i] * z[j] for i, j in terms))
            self.assertGreaterEqual(abs(vals[13]), item["gap"])
            F, J = fox.old.value(fox.equations(h, k, *key), u)
            self.assertEqual(
                [fox.x.dot(row, vals) for row in fox.f.BASE + [fox.row(*key)]],
                [fox.A * r for r in F],
            )
            self.assertNotEqual(det([[r[i] for i in free] for r in J]), 0)
        self.assertFalse(seeds)
        self.assertEqual(pairs, {tuple(q["pair"]) for q in p["success"]})
        self.assertEqual(len(p["collisions"]), 375)

    def test_signed_fox_minors(self):
        p = panel("fox")
        q = get("fox", XXV)
        roots = fox.read("fox_cones.txt")
        columns = list(combinations(range(14), 3))
        self.assertEqual([r["leaves"] for r in p["success"]], [68, 76, 84, 87])
        for h, entry in enumerate(p["success"]):
            extra = fox.row(*entry["pair"])
            for index, record in enumerate(entry["regions"]):
                # Inside the first leaf of every triangle pair, rebuild
                # each signed determinant using a different omitted row.
                rays = []
                for i, ids in enumerate(record["root"]):
                    triangles = [q["cones"]["rays"][i][j] for j in ids]
                    rays.append(
                        [[x * ((1 << 224) // sum(v)) for x in v] for v in triangles]
                    )
                it = iter(roots[12 * h + index])
                n = next(it)
                while n == -1:
                    side, i, j = [next(it) for _ in range(3)]
                    before = rays[side][:]
                    for k in range(3):
                        rays[side][k] = [
                            a + b for a, b in zip(before[k], before[j if k == i else k])
                        ]
                    n = next(it)
                u, w = [[sum(c) for c in zip(*v)] for v in rays]
                matrix = []
                for v in [u, w]:
                    for i, r in enumerate(fox.old.f.image(v)):
                        final = 0
                        for z, (a, b) in zip(extra, p["order"]):
                            if a == i + 1:
                                final += z * v[b - 1]
                            elif b == i + 1:
                                final += z * v[a - 1]
                        matrix.append(r + [final])
                j = 1 + (index % 5)
                self.assertGreater(u[j], 0)
                del matrix[6 + j]
                # Direct row expansion with one subdeterminant for each
                # column set. This uses no pivot choice or kernel quotient.
                prior = {0: 1}
                for r in matrix:
                    nxt = Counter()
                    for mask, value in prior.items():
                        if not value:
                            continue
                        for k, entry0 in enumerate(r):
                            if entry0 and not (mask >> k & 1):
                                sign = 1 - 2 * ((mask >> k).bit_count() % 2)
                                nxt[mask | 1 << k] += sign * entry0 * value
                    prior = nxt
                total = 0
                for _ in range(n):
                    ids, c = columns[next(it)], next(it)
                    mask = (1 << 14) - 1 - sum(1 << id0 for id0 in ids)
                    total += c * (-1) ** (13 + j + sum(ids)) * prior[mask]
                self.assertGreater(total, 0)
                self.assertGreater(record["least"], 0)

    def test_walsh_literal(self):
        report = panel("walsh")
        self.assertEqual([p["core"] for p in report["examples"]], [62, 61, 67])
        self.assertEqual(
            report["signed"], [[0, 75616, 138684, 0], [1, 75512, 138372, 0]]
        )
        self.assertEqual(sum(r[1] for r in report["signed"]), report["join"][-2])
        self.assertEqual(report["legacy"]["signed"], get("walsh")["signed"])
        for prog in report["examples"]:
            for bit in range(16):
                v = [0] + [2 * int(i == bit) for i in range(16)]

                def read(t):
                    return (-1 if t < 0 else 1) * v[abs(t)]

                for i, j, e in prog["ops"]:
                    r = read(i) + read(j)
                    a = 1 << max(0, -e)
                    self.assertEqual(r % a, 0)
                    v.append((r // a) << max(e, 0))
                self.assertEqual(
                    [read(t) for t in prog["outputs"]],
                    [2 * (-1) ** (j & bit).bit_count() for j in range(16)],
                )
            if "trace" in prog:
                t = prog["trace"]
                self.assertEqual(max(t["widths"]), 29)
                s = prog["mixed"][2]
                self.assertIn(s, t["retired"][t["last"] - 17])
                self.assertLessEqual(t["last"], t["reset"])
                for i, last in enumerate(t["retired"]):
                    later = {abs(k) for a, b, e in prog["ops"][i + 1 :] for k in [a, b]}
                    self.assertTrue(later.isdisjoint(last))

    def test_paid_current_and_cutoff(self):
        report = panel("phase")
        probe = report["probe"]
        self.assertEqual((probe["stage"], probe["joint"], probe["least"]), (46, 4, 2))
        self.assertEqual(probe["cyclic"], [72, [381, 387]])
        self.assertEqual(probe["chosen"][4:6], [[39, 42], [2, 3]])
        # Independent 3 by 3 matrix product for the chosen ordered current.
        a = [[0, 1, 0], [0, 1, 0], [0, 0, 0]]
        b = [[2, 0, 0], [0, 1, 1], [0, 0, 0]]

        def probe_word(m):
            d = [[1, 0, 0], [0, 0, 1], [0, 0, 0]]
            for i in range(8):
                r = b if m >> i & 1 else a
                d = [
                    [
                        sum(d[k][h] * r[h][j] - r[k][h] * d[h][j] for h in range(3))
                        for j in range(3)
                    ]
                    for k in range(3)
                ]
            return d[0][2]

        self.assertEqual(
            [sum(map(probe_word, records)) for records in probe["records"]], [39, 42]
        )
        self.assertEqual(report["cutoff"]["count"], factorial(9) + 2 * factorial(8))
        for r in report["cutoff"]["delta"]:
            self.assertTrue(all(c == 0 and a > 0 and b > 0 for c, a, b in r["forms"]))
        self.assertEqual(report["prior"], [22356, 7247894])
        self.assertEqual(
            [w["conditioned"] for w in report["prices"]],
            [[0, 57321, 0, 0]] * 2 + [[6, -4100, 99270, 374934]],
        )

    def test_extended_walsh_regret(self):
        report = panel("phase")
        forms = report["phase"]["pooled"]
        self.assertEqual(len(report["bank"]), 30)
        self.assertEqual(len(forms["pairs"]), 56)
        self.assertEqual(
            [t["optimum"]["ties"] for t in forms["results"]], [[11], [10, 11], [16, 17]]
        )
        raw = phase.p.extend(get("clocks", XXV))
        for (start, end), q in zip([(0, 6), (0, 7), (6, 7)], forms["results"]):
            # Lower endpoints of the stored clock intervals, using direct
            # integer weighted dot products over the 16 inputs.
            price = [0] * 30
            for t in [start, end]:
                base = [raw["scale"]] + [u[0] for u in raw["K"][t][1:3]]
                for a, b in forms["pairs"]:
                    for u, v in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                        fees = [
                            base[min(2, j.bit_count())]
                            * (2 + u * (-1) ** (a & j).bit_count())
                            * (2 + v * (-1) ** (b & j).bit_count())
                            for j in range(16)
                        ]
                        values = [
                            sum(x * y for x, y in zip(fees, r))
                            for _, _, r in report["bank"]
                        ]
                        low = min(values)
                        price = [max(x, t0 - low) for x, t0 in zip(price, values)]
            self.assertEqual(
                [j for j, v in enumerate(price) if v == min(price)],
                q["optimum"]["ties"],
            )
            lo, hi = q["optimum"]["interval"]
            self.assertTrue(lo <= min(price) <= hi)

    def test_paid_regret_and_interactions(self):
        p = panel("phase")
        for i, v in enumerate(p["prices"]):
            t, a, b, c = v["conditioned"]
            self.assertEqual(v["paid"], [t, a + 9, b, c])
            lower, upper = v["saving"]
            self.assertEqual(lower > 0, i == 2)
            self.assertEqual(upper > 0, i == 2)
        old = get("phase")["walsh"]["extended"]["pooled"]["results"]
        new = p["phase"]["pooled"]["results"]
        self.assertEqual(p["bank"][16][0], "independent160")
        for index, w in enumerate(p["submenus"]):
            self.assertEqual([r[0] for r in w["menus"]], list(range(512)))
            certs = {
                (i, tuple(r["peak"])): set(covered)
                for i, covered, r in w["certificates"]
            }
            for mask, price, win in w["menus"]:
                optimum = (new if mask & 4 else old)[index]["optimum"]
                self.assertEqual(price, optimum["polynomial"])
                self.assertEqual(win, optimum["ties"])
                ids = set(range(12)) | {
                    i for i in range(12, 30) if mask >> (i // 2 - 6) & 1
                }
                for j in win:
                    self.assertTrue(ids <= certs[j, tuple(price)])

    def test_address_faults(self):
        p = panel("recovery")["faults"]
        self.assertEqual(p["edges"], [[0, 2], [0, 3], [1, 2], [1, 3], [1, 4], [3, 4]])
        for d, tests, words, readings in p["designs"]:
            self.assertEqual(len(tests), (3 * d + 1) // 2)
            self.assertEqual(
                min((words[i] ^ words[j]).bit_count() for i, j in p["edges"]), d
            )
            for value, erase, mask in readings:
                for i, j in p["edges"]:
                    self.assertFalse((mask >> i) & (mask >> j) & 1)
            for i, word in enumerate(words):
                for answer, erase, mask in readings:
                    diff = answer ^ word
                    if erase is not None:
                        diff &= ~(1 << erase)
                    self.assertEqual(
                        bool(mask >> i & 1), diff.bit_count() <= (d - 1) // 2
                    )

    def test_walsh_reschedules(self):
        p = panel("phase")
        from composition.twentythree.walsh import circuits
        from composition.twentyseven import walsh

        programs = circuits()
        programs.update(walsh.prior.circuits())
        programs.update(
            zip(["opposite_chain", "opposite_fork", "isolated"], walsh.last.examples())
        )
        programs.update(
            zip(["same_chain", "same_fork"], panel("walsh")["examples"][:2])
        )
        self.assertEqual(len(p["schedules"]), 17)
        for record in p["schedules"]:
            prog = programs[record["name"]]
            self.assertEqual(record["price"], 21)
            self.assertEqual([i for i, n in record["visits"]], [20, 21])
            seq = record["order"]
            self.assertEqual(sorted(seq), list(range(17, len(prog["ops"]) + 17)))
            if record["barrier"]:
                h = prog["mixed"][-1]
                self.assertEqual(set(seq[: h - 16]), set(range(17, h + 1)))
            needed = set(map(abs, prog["outputs"]))
            for i, d, w in zip(
                reversed(seq),
                reversed(record["retired"]),
                reversed(record["widths"]),
                strict=True,
            ):
                self.assertEqual(len(needed), w)
                needed.remove(i)
                refs = {abs(x) for x in prog["ops"][i - 17][:2] if x}
                self.assertEqual(refs - needed, set(d))
                needed.update(refs)
            self.assertEqual(needed, set(range(1, 17)))
