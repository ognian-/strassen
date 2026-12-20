"""Cross-checks for the continuation theorem, finite menus and exclusion certificates."""

import json
import unittest
from collections import Counter
from fractions import Fraction
from functools import cache, reduce
from itertools import permutations, product
from operator import and_

from composition.campaign23 import ARCHIVE, PANELS
from composition.geometry import basis, indices
from composition.six.yields import base
from composition.thirteen.matrix import encode, variants
from composition.twentythree import (
    compiler,
    dispatch,
    execution,
    fold,
    hybrids,
    lifts,
    representations,
    transport,
    variations,
    witness,
)
from composition.twentytwo import isomorphisms
from composition.twentytwo.rotations import a as trees
from composition.twentytwo.steering import tensor


@cache
def get(name):
    return json.loads((ARCHIVE / (name + ".json")).read_text())


def terms(host, m):
    return [
        list(map(int, l.split()))
        for i, l in enumerate(encode(host).splitlines())
        if m >> i & 1
    ]


class Profiles(unittest.TestCase):
    def test_strict_separation(self):
        # Exhaust a separate four-label cost model with shared work before
        # and after an adjacent pair. The two histories use different loads.
        perms = list(permutations(range(4)))

        def charge(k, o):
            paid = set()
            for h in o:
                paid.update([h, 4 + h % 2, 6])
                if h == k:
                    break
            return sum(1 + ((k + 2) * i + 3) % 7 for i in paid)

        table = {o: [charge(i, o) for i in range(4)] for o in perms}

        def bill(w, o):
            return sum(x * y for x, y in zip(w, table[o]))

        histories = [[5, 3, 7, 1], [4, 2, 9, 10]]
        done = 0
        for o in perms:
            for d in range(3):
                i, j = o[d : d + 2]
                mate = (*o[:d], j, i, *o[d + 2 :])
                delta = [bill(w, o) - bill(w, mate) for w in histories]
                if delta[0] == delta[1]:
                    continue
                l = table[mate][i] - table[o][i]
                r = table[o][j] - table[mate][j]
                self.assertGreater(min(l, r), 0)
                offset = sum(delta)
                future = [0] * 4
                future[i] = r * max(0, offset)
                future[j] = l * max(0, -offset)

                def bounds():
                    return 1 + max(
                        2 * l * r * bill(w, p) + bill(future, p)
                        for w in histories
                        for p in perms
                    )

                scale = bounds()
                future[i] += scale * r
                future[j] += scale * l
                for t in reversed(o[:d]):
                    future[t] += bounds()
                opts = []
                for w in histories:
                    bills = {p: 2 * l * r * bill(w, p) + bill(future, p) for p in perms}
                    opt = {p for p, x in bills.items() if x == min(bills.values())}
                    self.assertTrue(
                        all(p[:d] == o[:d] and set(p[d : d + 2]) == {i, j} for p in opt)
                    )
                    opts.append(opt)
                self.assertFalse(opts[0] & opts[1])
                done += 1
        self.assertGreater(done, 60)

    def test_actual_orders(self):
        labels, data = representations.cube()
        for key, row in get("representations")["cases"].items():
            mode = int(key)
            self.assertEqual(row["first"], 8)
            self.assertEqual(row["history"][0], row["history"][1])
            self.assertGreater(row["gap"], 0)
            self.assertEqual(
                row["gap"], row["joint"][0] - sum(x[0] for x in row["after"])
            )
            for b in range(2):
                counts = Counter({i: 1 for i in range(256) if i.bit_count() % 2 == b})
                counts[0] += row["bias"]
                counts = Counter({i: r * row["repeat"] for i, r in counts.items()})
                counts.update(dict(row["future"]))
                cost, order, ties = row["after"][b]
                self.assertEqual(cost, representations.price(data, mode, counts, order))
                self.assertEqual(order[:7], labels[:-1])
                self.assertEqual(order[7], 0 if b else 10)

    def test_selected_addresses(self):
        for layer, want in zip(get("variations"), [1592, 360]):
            self.assertEqual(layer["common"], want)
            self.assertEqual(len(set(map(tuple, layer["rows"]))), want)
            for minor in layer["minors"]:
                self.assertEqual({i for i, j, c in minor["pivots"]}, set(range(want)))
                self.assertEqual(len({j for i, j, c in minor["pivots"]}), want)
                self.assertFalse(minor["kernel"])
                self.assertTrue(all(0 < c < 1000000007 for i, j, c in minor["pivots"]))
            if layer["symbolic"]:
                for f, scale, h, b in layer["rows"]:
                    v = list(variations.small(f, -scale - 2))
                    if h >= 0:
                        v[h] += 1 << b
                    self.assertEqual(variations.mask(v), f | 64)
                    self.assertEqual(v[23], 2 * v[0] ** 2 - 1)

    def test_full_digits(self):
        a = get("materialize")
        self.assertEqual(len(a["rows"]), 228)
        self.assertEqual(a["remaining"], 132)
        # Chebyshev doubling modulo a new composite modulus.
        for e, _ in get("variations")[1]["exponents"]:
            x = e // 16
            mod = 16 * x * x
            u, v = variations.power(x, e // 2, mod)
            self.assertEqual((2 * u * u - 2) % (4 * x), 0)
            self.assertEqual((2 * u * v) % mod, 0)
        self.assertEqual(a["widths"], [5905563, 3374593, 843612, 843652])

    def test_shape(self):
        q = get("comparisons")
        self.assertEqual(len(q["records"]), 96)
        for t in range(1, 5):
            r = [x for x in q["records"] if x["n"] == t]
            self.assertEqual(len({x["digest"] for x in r}), 1)
            self.assertEqual({x["cold"][0] for x in r}, {8193 - 2 ** (13 - t)})
            self.assertTrue(all(x["rule"] == "full" and x["ties"] > 0 for x in r))

    def test_joint_readings(self):
        for name, p in witness.features(witness.ARCHIVE).items():
            panel = get("witness")[name]
            self.assertEqual(
                panel["pooled"], witness.rank(p[panel["best"]]) + len(panel["added"])
            )
            for block in panel["offsets"]:
                self.assertEqual(len(block["plans"]), len(p))
                for i, j in [
                    (0, block["shift"]),
                    (len(p) - 1, (block["shift"] - 1) % len(p)),
                ]:
                    a, b = p[i], p[j]
                    m = len(a[0]) // 2
                    missing = (
                        witness.rank(a)
                        + witness.rank(b)
                        - witness.rank([x[:m] for x in a + b])
                    )
                    self.assertEqual(len(block["plans"][i]), missing)
                    self.assertEqual(
                        sum(k >= 2 * m + (len(a[0]) % 2) for k in block["plans"][i]),
                        witness.rank(a) + witness.rank(b) - witness.rank(a + b),
                    )


class TreesAndDispatch(unittest.TestCase):
    def test_common_values(self):
        copies = hits = 0
        for r, group in zip(get("rotations"), get("common_values"), strict=True):
            self.assertEqual(r["z"], group["z"])
            best = r["subsets"][0][1]
            for (m, price, _), (w, n, pts) in zip(
                r["subsets"], group["cases"], strict=True
            ):
                self.assertEqual(m, w)
                self.assertEqual(bool(n), price == best)
                if m.bit_count() == 1:
                    copies += n
                if not n:
                    self.assertFalse(pts)
                    continue
                hits += 1
                self.assertEqual(len(set(pts)), best + 1)
                self.assertTrue({0, r["p"], r["q"], r["z"]} <= set(pts))
                for i in indices(m):
                    seen = {0}
                    for _ in range(best):
                        seen |= set(pts) & {
                            trees.normalize(16, x ^ b)
                            for x in seen
                            for b in r["graphs"][i]
                            if x & b in (0, b)
                        }
                    self.assertEqual(seen, set(pts))
        self.assertEqual((copies, hits), (159600, 108))

    def test_hybrids(self):
        panel = json.loads((dispatch.ARCHIVE / "compiler.json").read_text())
        programs = [dispatch.signed(panel, r) for r in panel["results"]]
        programs.append(dispatch.schoolbook()[0])
        programs.extend(
            hybrids.expand(r["program"])[0] for r in get("compiler")["front"]
        )
        self.assertEqual(len(programs), 250)

        # Reconstruct the charges from signed operands backwards without using
        # any of the archived dependency cones.
        def bill(prog, mask):
            need = {abs(prog["outputs"][i]) for i in indices(mask)}
            count = mul = 0
            for j in reversed(range(len(prog["ops"]))):
                if 19 + j in need:
                    op, l, r = prog["ops"][j]
                    need.update((abs(l), abs(r)))
                    count += 1
                    mul += op == "*"
            return count - mul, mul

        bills = [[bill(p, m) for p in programs] for m in range(512)]
        out = get("hybrids")
        self.assertEqual(
            (len(out["failures"]), len(out["breaks"]), out["states"]), (178, 10, 512)
        )
        active = set()
        for rate, rows in zip(out["rates"], out["improvements"], strict=True):
            x = Fraction(rate)
            expected = []
            for mask, charges in enumerate(bills):
                vals = [u * x.denominator + v * x.numerator for u, v in charges]
                best = min(vals)
                gap = min(vals[:150]) - best
                if gap:
                    expected.append(
                        [mask, vals.index(best), str(Fraction(gap, x.denominator))]
                    )
            self.assertEqual(expected, rows)
            for m, i, gain in rows:
                active.add(m)
                self.assertGreaterEqual(i, 150)
                self.assertGreater(Fraction(gain), 0)
                self.assertEqual(out["labels"][m][0], m)
                self.assertGreaterEqual(
                    out["labels"][m][1][out["rates"].index(rate)], 150
                )
        self.assertEqual(len(active), 177)
        self.assertEqual(len(out["improvements"][out["rates"].index("33")]), 165)

    def test_all_trees(self):
        patterns = Counter()
        for r in get("rotations"):
            prices = {j: x for j, x, _ in r["subsets"]}
            self.assertEqual(len(prices), 15)
            bad = [i for i, v in prices.items() if v > prices[1]]
            self.assertEqual(
                r["minimal"],
                [i for i in bad if not any(j & i == j and i != j for j in bad)],
            )
            patterns[prices[1]] += 1
            for mask, n, path in r["subsets"]:
                seen = {0}
                self.assertEqual(len(path), n)
                for x, y, m in path:
                    self.assertIn(x, seen)
                    self.assertNotIn(y, seen)
                    self.assertIn(x & m, (0, m))
                    self.assertTrue(all(m in r["graphs"][i] for i in indices(mask)))
                    self.assertEqual(trees.normalize(16, x ^ m), y)
                    seen.add(y)
                self.assertTrue({r[k] for k in ["p", "q", "z"]} <= seen)
        self.assertEqual(patterns, {11: 8, 12: 8})

    def test_conditional_turnover(self):
        for key, g in get("angles").items():
            self.assertEqual(len(g["graphs"]) * 2450, sum(g["labels"].values()))
            self.assertEqual(
                g["zero_control"] + g["labels"]["price"], len(g["graphs"]) * 2450
            )
            scores = [0, 0, 0]
            for x, y, h in g["groups"]:
                for (_, f, c, n, s), (_, b, d, m, t) in product(h, repeat=2):
                    if f and not b:
                        self.assertTrue(c)
                        scores[
                            (Fraction(s) < Fraction(t))
                            + 2 * int(Fraction(s) == Fraction(t))
                        ] += n * m
            self.assertEqual(scores, g["pairs"])
        self.assertEqual(get("angles")["local"]["pairs"], [257, 647, 332])

    def test_compiler(self):
        a = get("compiler")
        self.assertEqual(a["total"], 216 * (1 + 5 * 41))
        self.assertEqual(sum(n for k, n in a["stats"]), a["total"])
        for t in a["front"] + a["examples"]:
            r = t["program"]
            compiler.verify(r)
            self.assertEqual(compiler.live(r), r["peak"])
            self.assertLessEqual(r["lower"], r["adds"])
            if "threshold" in t:
                self.assertEqual(
                    t["strict"],
                    t["threshold"] is None or r["adds"] < Fraction(t["threshold"]),
                )
            x = tuple(range(-8, 1))
            y = tuple(range(20, 29))
            self.assertEqual(
                compiler.p.execute(r, x, y),
                [
                    sum(x[k // 3 * 3 + j] * y[j * 3 + k % 3] for j in range(3))
                    for k in indices(r["mask"])
                ],
            )
        self.assertEqual(sum(t["strict"] for t in a["front"]), 19)

    def test_steering(self):
        a = get("steering")
        for r in a["holdout"]:
            self.assertGreaterEqual(r["h"], a["train"])
            rows = r["rows"]
            self.assertEqual(len(rows), 30)
            s = [10 * w + Fraction(z) for _, _, w, z, *_ in rows]
            best = s.index(max(s))
            worse = [i for i, t in enumerate(rows) if t[4] < rows[best][4]]
            self.assertEqual(len(worse), r["angle"]["all"]["missed"])
            self.assertEqual(r["support"]["all"]["gap"], 0)

    def test_breakpoints(self):
        a = get("dispatch")
        self.assertFalse(a["original"]["breaks"])
        self.assertFalse(a["original"]["failures"])
        z = a["augmented"]
        self.assertEqual(len(z["breaks"]), 21)
        self.assertEqual(len(z["failures"]), 31)
        self.assertEqual(z["after"], [reduce(and_, row) for row in zip(*z["before"])])
        for x in z["breaks"]:
            j = z["rates"].index(x)
            left, tie, right = z["before"][j - 1 : j + 2]
            self.assertTrue(any(not a & b for a, b in zip(left, right)))
            self.assertTrue(all((a | b) & ~c == 0 for a, b, c in zip(left, right, tie)))

    def test_future_words(self):
        for k, r in get("dispatch").items():
            f = get("fold")[k]["known"]
            self.assertEqual(f["states"], 64 if k == "original" else 512)
            labels = {x: i for i, (x, menu) in enumerate(f["decoder"])}
            state = labels[0]
            prev = 0
            for m, rate, h, *_ in r["stream"]:
                bit = (prev ^ m).bit_length() - 1
                state = f["transitions"][state][bit][0]
                picked = f["decoder"][state][1][rate]
                self.assertTrue(r["before"][rate][m] >> picked & 1)
                prev = m
            for d, j, x in f["blockers"]:
                self.assertFalse(r["before"][j][x] & r["before"][j][x ^ d])
        self.assertEqual(get("fold")["counts"], [1873, 60, 468])
        for k, (row, answer) in get("fold")["examples"].items():
            self.assertEqual(fold.analyze([row])["states"], answer["states"])


class Transport(unittest.TestCase):
    def test_stripped_cycles(self):
        for k, r in get("transport").items():
            data = transport.instance(k)
            self.assertEqual(sum(sum(row.values()) for m, row in r["census"]), 17973)
            mixed = sum(row.get("mixed", 0) for m, row in r["census"])
            self.assertEqual(mixed, 1 if k == "107" else 404)
            for core in r["cores"]:
                c = core["edges"]
                self.assertEqual(len(core["vertices"]), c.bit_count())
                self.assertEqual(transport.cycle(data[1], c), c)
                self.assertEqual(
                    {min(s["ranks"]) == 18 for s in core["sections"].values()},
                    {True, False},
                )
                for v in core["sections"].values():
                    m, z = v["example"]
                    self.assertEqual(transport.cycle(data[1], m), c)
                    self.assertEqual(z > 0, "trials" in v)
                    if z > 0:
                        self.assertEqual(len(v["trials"]), 17)

    def test_two_more_digits(self):
        g = get("lifts")["digits"]
        for k, v in g.items():
            raw = json.loads((witness.ARCHIVE / "lifts.json").read_text())
            case = next(
                z for z in raw["products"]["cases"].values() if z["trial"] == int(k)
            )
            for fixed, rows in zip([True, False], v):
                for r, recipe in zip(rows, case["recipes"]):
                    if r["witness"]:
                        t = r["witness"]
                        self.assertEqual(
                            [x % 32 for x in lifts.c.replay(lifts.c.SHAPE, t)],
                            list(lifts.c.bits(lifts.c.SHAPE, case["tensor"])),
                        )
                        for term, pattern in zip(t, recipe):
                            for vec, mask in zip(term, pattern):
                                self.assertEqual(
                                    sum((x & 1) << j for j, x in enumerate(vec)), mask
                                )
                                if fixed:
                                    self.assertEqual(
                                        sum(
                                            int(bool(x)) << j for j, x in enumerate(vec)
                                        ),
                                        mask,
                                    )
        self.assertEqual([sum(z["counts"][-1] for z in r) for r in g["61"]], [0, 0])
        self.assertEqual([sum(z["counts"][-1] for z in r) for r in g["186"]], [3, 2560])

    def test_inverse(self):
        for kk, v in get("lifts")["cuts"].items():
            self.assertEqual(len(v), 24)
            for r in v:
                best = r["best"]
                self.assertEqual(best["loss"], best["bound"])
                self.assertEqual(best["loss"], sum(best["losses"]))
                for frame in best["frames"]:
                    self.assertEqual(
                        [lifts.b.dot(x, best["projection"]) for x in frame],
                        [1 << k for k in range(17)],
                    )


class BinaryWindows(unittest.TestCase):
    def test_archive(self):
        self.assertEqual(len(set(PANELS)), 49)
        self.assertEqual(
            {p.name for p in ARCHIVE.glob("*.json")},
            {p + s + ".json" for p in PANELS for s in ("", "-seconds")},
        )
        for name in PANELS:
            self.assertTrue(get(name))
            self.assertGreater(get(name + "-seconds")["total"], 0)
        result = get("continue_span")
        keys = {(k, r[0]) for k, rows in result["rows"].items() for r in rows}
        self.assertEqual(len(keys), 1001)
        self.assertEqual(sorted(result["eligible"].values()), [115, 886])
        audits = get("span_check")
        branches = 0
        for k, rows in result["rows"].items():
            for orig, check in zip(rows, audits[k], strict=True):
                m, points, hits, checked, trials = check
                self.assertEqual(m, orig[0])
                self.assertEqual(2 * hits, (points + 1) * orig[1])
                self.assertEqual(bool(checked), bool(orig[1]))
                self.assertGreaterEqual(trials, checked)
                self.assertEqual(checked, hits)
                branches += checked
        self.assertEqual(branches, 41920)

    def test_ledger(self):
        out = get("ledger")
        self.assertEqual(out["total"], 1201)
        self.assertEqual(out["open8"], {"sensitive": 244, "auto": 1081})
        self.assertEqual(sum(out["open8"].values()) + out["total"], 2526)
        self.assertEqual(
            out["open9"], 5934833 - sum(sum(r) for r in out["nine"].values())
        )
        self.assertEqual(out["open9"], 5928150)
        self.assertEqual(sum(k == "laderman" for k, m in out["previous"]), 16)
        self.assertEqual(
            sum(sum(r.values()) for r in out["eight"].values()) - out["overlaps"],
            out["total"],
        )

    def test_unlimited_control(self):
        for i, x, y in get("uncapped"):
            self.assertEqual(x[0], y[0])
            self.assertFalse(y[1])
            self.assertTrue(x[3] and y[3])
        for rows in get("continue_span")["rows"].values():
            for m, result, i, u, c, pairs, tests, extensions, plant, *good in rows:
                self.assertTrue(u)
                self.assertEqual(bool(result), bool(c))
                self.assertEqual(len(good), len(basis(good)))
                self.assertTrue(all(not (x & c).bit_count() % 2 for x in good))

    def test_remaining_masks(self):
        reps = get("representatives")
        out = get("ledger")
        open8 = set()
        for group, items in out["representatives8"].items():
            allowed = group == "another_direction"
            self.assertEqual(len(items), 346 if allowed else 664)
            for i in items:
                r = reps[i]
                k, m = r["host"], r["mask"]
                row = next(v for v in get("matrix")[k] if v[0] == m)
                self.assertEqual(bool(row[5]), allowed)
                members = {(k, m)} | {(h, n) for h, n, *_ in r["copies"]}
                self.assertTrue(open8.isdisjoint(members))
                open8.update(members)
        self.assertEqual(len(open8), 1325)
        self.assertTrue(open8.isdisjoint(tuple(x) for x in out["previous"]))
        self.assertTrue(open8.isdisjoint(tuple(v) for i, x, v in out["transfers"]))
        failed = {(k, m) for k, rows in get("replay").items() for m, *_ in rows}
        self.assertTrue(open8.isdisjoint(failed))
        sizes = []
        for name in ("nine", "backfill"):
            cases = {
                (k, m)
                for k, rows in get(name).items()
                for m, *rest in rows
                if name == "backfill" or not rest[1]
            }
            left = cases - failed
            sizes.append(len(left))
            self.assertTrue(all(m in out["sampled_open9"][k] for k, m in left))
        self.assertEqual(sizes, [806, 3309])
        self.assertEqual(sum(map(len, out["sampled_open9"].values())), sum(sizes))

    def test_exact_copies(self):
        hosts = dict(variants())
        reps = get("representatives")
        self.assertEqual(sum(1 + len(v["copies"]) for v in reps), 2557)
        for i, src, dst in get("ledger")["transfers"]:
            r = reps[i]
            sig = isomorphisms.codes(terms(hosts[r["host"]], r["mask"]))
            for k, m, auto, perm, addr in r["copies"]:
                if [k, m] not in [src, dst]:
                    continue
                target = isomorphisms.codes(terms(hosts[k], m))
                self.assertEqual(sorted(addr), list(range(15)))
                self.assertEqual(sorted(perm), [0, 1, 2])
                for j, v in enumerate(sig):
                    self.assertEqual(
                        {sum(1 << addr[b] for b in indices(z)) for z in v},
                        target[perm[j]],
                    )

    def test_independent_rejections(self):
        for k, v in get("replay").items():
            checks = {x[0]: x for x in v}
            self.assertEqual(len(checks), len(v))
            for m, why, n, active, inside, examined, ext, leg, side, *rest in get(
                "forced"
            )[k]:
                if why:
                    x = checks[m]
                    self.assertEqual(x[:4], [m, 2, leg, side])
                    self.assertLess(x[5] + x[6], (x[4] + 1) // 2)
                    self.assertTrue(x[8])
            for panel in ["lower", "backfill"]:
                for x in get(panel)[k]:
                    if x[1]:
                        self.assertEqual(checks[x[0]], [x[0], 14 - x[20], x[18], x[19]])

    def test_direct_covers(self):
        for k, h in variants():
            m, path, rows = get("ledger")["examples"][k]
            t = terms(h, m)
            for leg, u in path:
                for a in t:
                    if a[leg] & (u & -u):
                        a[leg] ^= u
            self.assertEqual(tensor(t), tensor(rows))
            self.assertLessEqual(len(rows), 12)

    def test_sample(self):
        for k, v in get("nine").items():
            prior = {
                r[0] for r in json.loads((witness.ARCHIVE / "nine.json").read_text())[k]
            }
            self.assertFalse({x[0] for x in v} & prior)
            self.assertTrue(all(x[0].bit_count() == 15 for x in v))
            self.assertLessEqual(max(Counter(x[1] for x in v).values()), 64)
            self.assertEqual(
                [x[0] for x in get("lower")[k]], [x[0] for x in v if not x[2]]
            )


class Forward(unittest.TestCase):
    def test_probe_charges(self):
        q = get("execution")
        self.assertEqual(q["tuples"], 24 * (16 + 24 * 68))
        self.assertEqual(len(q["streams"]), 24)
        for k, s in q["policies"].items():
            for r, record in zip(q["streams"], q["results"][k], strict=True):
                lag = sum(
                    min([j - t for j in s + [24] if j >= t]) for t in r["switches"]
                )
                bill = sum(r["batches"][j][0] + r["batches"][j][1] for j in s)
                for j, z in enumerate(r["batches"]):
                    p = max((i for i in s if i <= j), default=None)
                    bill += z[3] if p is not None and r["batches"][p][4] else z[2]
                self.assertEqual(record[:2], [r["training"] + bill, lag])
        self.assertEqual(execution.fit(q["streams"][:12]), q["training"])

    def test_frozen_limits(self):
        for q in get("primes"):
            self.assertEqual(q["limit"], 9000000 if q["degree"] == 4 else 200000000)
            pay = {v: (w, h) for v, w, h in q["prices"]}
            for name, r in q["selected"].items():
                bs = [base(q["degree"], x) for x in range(q["start"], q["start"] + 32)]
                cs = r["constants"]
                for j, seq in enumerate(
                    (
                        [b + c for b in bs for c in cs],
                        [b + c for b in bs for c in reversed(cs)],
                        [b + c for c in cs for b in bs],
                    )
                ):
                    calls = [pay[v] for v in seq]
                    self.assertEqual(sum(a for a, b in calls), r["divisions"])
                    h, n, last, cost, remain = r["charged"][j]
                    self.assertEqual(sum(b for a, b in calls[:n]), h)
                    self.assertEqual(sum(a for a, b in calls[:n]), cost)
                    self.assertEqual(cost + last + remain, q["limit"])
                    if n < len(seq):
                        self.assertLess(last, calls[n][0])
