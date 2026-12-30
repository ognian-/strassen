"""Independent finite controls for LVIII's marked readings."""

import json
from fractions import Fraction
from itertools import combinations, pairwise, permutations, product
from pathlib import Path
from unittest import TestCase

from composition.fiftyeight import geometry as g
from composition.fiftyeight import geometryoverlap as o
from composition.fiftyeight import geometryplaces as m
from composition.fiftyeight import geometryproof as w

ROOT = Path(__file__).parent / "artifacts/campaign58"


def saved(panel):
    return json.loads((ROOT / f"geometry{panel}.json").read_text())


class LatticeTests(TestCase):
    def test_receipt(self):
        old = json.loads(g.OLD.read_text())
        rows = saved("minus")
        self.assertEqual(rows["labels"], old["labels"])
        self.assertEqual(
            [(k["p"], len(k["classes"]), k["least_price_sum"]) for k in rows["cases"]],
            [(2, 13, 1698), (3, 1, 1330), (101, 1, 1096)],
        )
        for k in rows["cases"]:
            before = next(v for v in old["cases"] if (v["p"], v["t"]) == (k["p"], -3))
            self.assertEqual(k["minimum"], before["representative"]["length"])
            self.assertEqual(k["least_depth"], before["budgets"]["minimum"])
            for c in k["classes"]:
                a = c["minimum_sum_assignment"]
                self.assertEqual(set(a), set(range(20)))
                self.assertTrue(
                    all(
                        i in c["cross_minimizers_by_column"][j] for j, i in enumerate(a)
                    )
                )
                self.assertEqual(c["length"], sum(c["exponents"]))
                self.assertEqual(c["check"]["whole_slack"], 0)

    def test_two_prices(self):
        for rec in saved("")["signs"]:
            if rec["p"] != 2:
                continue
            self.assertEqual(
                [x["minimum"][:2] for x in rec["history"]["policies"]],
                [[4, 6], [5, 12]],
            )
            self.assertEqual(sorted(len(L) for L in rec["groups"]), [6, 6, 8])
        # Solve the reduced common-budget problem from integral allowances.
        for u, v in product(range(13), repeat=2):
            allowed = [i for i in range(13) if 12 - i <= u and i <= v]
            self.assertEqual(bool(allowed), u + v >= 12)

    def test_hidden_sign(self):
        old = json.loads(g.OLD.read_text())["cases"][0]["classes"]
        new = saved("minus")["cases"][0]["classes"]
        u = [min(x["prices"][i] for x in old) for i in range(20)]
        bills = [
            [max(x - y for x, y in zip(c["prices"], u, strict=True)) for c in L]
            for L in (old, new)
        ]
        self.assertEqual(list(map(min, bills)), [6, 9])
        regret = [max(a - 6, b - 9) for a, b in zip(*bills, strict=True)]
        self.assertEqual(min(regret), 2)
        self.assertEqual([k for k, t in enumerate(regret) if t == 2], [7, 8])

    def test_local(self):
        a = saved("")["local"]
        U, V = a["u"], a["v"]
        self.assertEqual(max(map(abs, U + V)), 3)
        scores = set()
        for row, i, k in a["pairs"]:
            pairs = [(x, y) for x in [*U, 0] for y in [*V, 0]]
            pos = (U[i[0]], V[i[1]])
            if k > 0:
                pairs.append(pos)
            else:
                pairs.remove(pos)
            n = len(pairs)
            mu = Fraction(sum(x for x, _ in pairs), n)
            nu = Fraction(sum(y for _, y in pairs), n)
            val = sum((x - mu) * (y - nu) for x, y in pairs) / n
            self.assertEqual(str(val), row)
            scores.add(val)
        self.assertEqual(len(scores | {0}), 73)
        self.assertEqual(len(saved("")["hull"]["codes"]), 36)


def subtorus(panel):
    # Independent subgroup generation on the actual ratios before normalizing.
    x, y, z = [m.MARKS[t][1] for t in panel]
    generators = (m.op(y, m.gp(x, 3)), m.op(z, m.gp(x, 3)))
    visited = {(0, 0, 0, 0)}
    queue = list(visited)
    for a in queue:
        for b in generators:
            u = m.op(a, b)
            if u not in visited:
                visited.add(u)
                queue.append(u)
    return {(a, b, c) for a, b, c, k in visited if k == 0}


class Locations(TestCase):
    def test_all_orders(self):
        self.assertEqual(set(m.MARKS), set(saved("places")["closed_points"]))
        K = list(product(range(4), range(4), range(2)))

        def sub(pred):
            return {k for k in K if pred(*k)}

        fibres = {
            "O1": sub(lambda a, b, c: a == b == 0),
            "O2": sub(lambda a, b, c: c == 0),
            "O3": sub(lambda a, b, c: c == (a + b) % 2),
            "O11": sub(lambda a, b, c: c == a % 2 == b % 2),
        }
        for menu in m.MENUS:
            for tag, roster in menu.items():
                for p in roster:
                    H = subtorus(p)
                    if tag == "T":
                        self.assertIn(
                            H,
                            [
                                sub(lambda a, b, c: c == a % 2),
                                sub(lambda a, b, c: c == b % 2),
                            ],
                        )
                    else:
                        self.assertEqual(H, fibres[tag])

    def test_prices(self):
        controls = saved("places")["checks"]
        self.assertEqual(
            [[k["marks"], k["slots"], k["purchases"]] for k in controls],
            [[13, 70, 12], [14, 42, 10]],
        )
        for row in controls:
            for v in row["all"]["places"]:
                self.assertTrue(
                    all(any(v not in t for t in g0) for g0 in row["menu"].values())
                )
        self.assertEqual(len(controls[0]["all"]["minimum"]), 5)
        self.assertEqual(
            {k: len(v["minimum"]) for k, v in controls[0]["individual"].items()},
            {"T": 3, "O1": 3, "O2": 2, "O3": 2, "O11": 2},
        )
        small = controls[1]
        self.assertEqual(len(small["all"]["minimum"]), 6)
        for a, b in combinations("ABCDQW", 2):
            self.assertTrue(
                any(all(a in p or b in p for p in g0) for g0 in small["menu"].values())
            )

    def test_thirteen(self):
        # Even the same availability *count* is not sufficient.
        self.assertEqual(
            {tuple(x) for x in saved("places")["low_degrees"]},
            {(1, 1, 2, 2, 3, 3), (1, 1, 2, 2, 3, 4), (1, 1, 1, 2, 2, 3, 3)},
        )
        self.assertFalse(
            any(sum(m.MARKS[c][0] for c in t) < 5 for x in m.MENUS for t in x["T"])
        )


class Gluing(TestCase):
    def test_comparison_sets(self):
        def maps(a, b):
            return {
                p
                for p in permutations(range(6))
                if all(p[x] == b[y] for x, y in zip(a, p, strict=True))
            }

        comparisons, self_maps = [], []
        for p in (11, 13, 17):
            a, b, c = (x % p for x in (5, 29, 145))
            self.assertEqual(len({a, b, c, 0}), 4)
            self.assertTrue((576 * 509 * (68**2 - 4 * 576)) % p)
            u, v = (int(pow(x, (p - 1) // 2, p) != 1) for x in (a, b))
            self.assertTrue(u or v)
            left = [j ^ (u, v, u ^ v)[j // 2] for j in range(6)]
            right = [j ^ (u + 2 * v) for j in range(4)] + [4, 5]
            comparisons.append(maps(left, right))
            self_maps.append(maps(left, left))
        self.assertEqual(list(map(len, comparisons)), [16] * 3)
        self.assertEqual(len(set.union(*comparisons)), 48)
        self.assertEqual(len(set.intersection(*self_maps)), 8)

    def test_transfer(self):
        # All 11 partitions checked directly on the mod-two polynomial upstairs.
        states = set()
        for C in o.partitions(6):
            poly = (1,)
            for k in C:
                poly = o.d.mul(poly, (-1,) + (0,) * (k - 1) + (1,))
            f, e = o.d.fixed(C, 1), o.d.fixed(C, 2)
            self.assertEqual((poly[-3] + poly[-1]) % 2, f % 2)
            states.add((f, e))
        self.assertEqual(states, {(1, 1), (2, 4), (4, 4), (4, 16), (8, 16), (16, 16)})
        work = saved("overlap")["nodes"]
        self.assertEqual(sum(v for _, v in work["seven"]), 2052)
        self.assertEqual({row[4] for row in work["examples"]}, {7, 0, -14})
        for f, curve, cyc, a, b, t in work["examples"]:
            self.assertEqual(b + 7 * f, work["same"])
            self.assertEqual(o.d.counts(tuple(curve), 7), (a, b, tuple(cyc)))
            self.assertEqual(o.decode(7, work["same"], t, f in (1, 8))[-2:], (b, a * a))
        for q, c, a, b, cyc, answers in work["cubic"]:
            self.assertEqual(o.d.cubic(c)[0], 2)
            bit = o.d.fixed(cyc, 1) in (1, 8)
            self.assertEqual(o.decode(q, *answers[:2], bit)[-2:], (b, a * a))

    def test_chains(self):
        data = saved("overlap")
        for r in data["charts"]:
            p = r["prime"]
            if p == 3:
                base = [1, 3, 9].index(r["lattice"])
                self.assertEqual(
                    r["images"],
                    [
                        [
                            p ** (min(t, 2 - base) + 2 * min(t, 1)),
                            p ** min(t, 2 - base),
                            t >= 2 and base == 0,
                        ]
                        for t in range(4)
                    ],
                )
        for r in data["damaged"]:
            size = r["p"] ** 2
            self.assertEqual(
                [r[k] for k in ("early", "late", "successive")],
                [size, size + 1, 2 * size],
            )
        # On three parents each pair reading below has a common response.
        for U in combinations((0, 1, 2), 2):
            self.assertTrue(
                any(
                    all(((x - 1, y - 1, x + y)[j]) % 3 == 0 for j in U)
                    for x, y in product(range(3), repeat=2)
                )
            )

    def test_two_boolean_cells(self):
        def outcomes(n):
            pair, late = [], []
            for x, y, z in product(range(3), repeat=3):
                pair.append((x, y))
                late.append((x, y) if z == 0 else ())
            sets = [set() for _ in range(5)]
            for history in product(range(27), repeat=n):
                early = tuple(pair[t] for t in history)
                final = tuple(late[t] for t in history)
                common = final[0] if len(set(final)) == 1 else ()
                for k, r in enumerate(
                    (early, common, (early, common), final, (early, final))
                ):
                    sets[k].add(r)
            return list(map(len, sets))

        self.assertEqual(outcomes(1), [9, 10, 18, 10, 18])
        self.assertEqual(outcomes(2), [81, 10, 90, 100, 324])

    def test_installation(self):
        # All graphs through a five-sibling family, testing their response
        # on every announced pair by independence of incidence columns.
        for p in (3, 5):
            links = list(combinations(range(p), 2))
            best = len(links)
            for mask in range(1 << len(links)):
                if mask.bit_count() >= best:
                    continue
                chosen = [e for j, e in enumerate(links) if mask >> j & 1]
                cols = [tuple((a == i) - (b == i) for a, b in chosen) for i in range(p)]
                if all(
                    any(
                        s * v != t * u
                        for (s, t), (u, v) in combinations(zip(x, y, strict=True), 2)
                    )
                    for x, y in combinations(cols, 2)
                ):
                    best = len(chosen)
            self.assertEqual(best, p - p // 3)


class ProofTests(TestCase):
    def test_batch_cost(self):
        graphs = saved("proof")["tables"]["five"]
        for j, k in enumerate(w.MODE):
            base = graphs[k]["outcomes"][0]["union"]
            y = [case["union"] - base for case in graphs[k]["outcomes"]]
            self.assertEqual(y[-1], 22)
            add = int(j == 2)
            records = graphs[k]["transitions"]["paths"]
            self.assertEqual(
                [r["peak"] for r in records],
                [118 + add, 111 + add, 95 + add, 95 + add, 22],
            )
            for r in records:
                peak, path, m = r["peak"], r["path"], r["simultaneous"]
                self.assertEqual((path[0], path[-1]), (0, 31))
                self.assertEqual(max(y[a] for a in path), peak)
                self.assertTrue(
                    all(
                        (a | b) == b and (a ^ b).bit_count() <= m
                        for a, b in pairwise(path)
                    )
                )
                inside = set(r["below"])
                self.assertIn(0, inside)
                self.assertNotIn(31, inside)
                # Every first boundary crossing has a peak-cost endpoint
                # even if a walk is allowed to undo an arbitrary edit.
                boundary = {
                    b
                    for a in inside
                    for b in range(32)
                    if b not in inside and (a ^ b).bit_count() <= m
                }
                self.assertEqual(min(y[b] for b in boundary), peak)

    def test_origins(self):
        # Independent forward walks on the five cuts. A terminal row is
        # paid once by every client whose own walk can reach it.
        raw = json.loads(w.RECORD.read_text())["summaries"]["five"]
        table = saved("proof")["tables"]["five"]
        for j, k in enumerate(w.MODE):
            for case in table[k]["outcomes"]:
                address = [1 << (i + 5 * ((case["edit"] >> i) & 1)) for i in range(5)]
                hits = []
                for root in range(5):
                    todo = [root]
                    seen = set()
                    while todo:
                        i = todo.pop()
                        if i in seen:
                            continue
                        seen.add(i)
                        todo.extend(
                            t
                            for t, row in enumerate(raw["cuts"])
                            if row[j] & address[i]
                        )
                    mark = sum(address[i] for i in seen)
                    hits.append(
                        {a for a, row in enumerate(raw["classes"]) if row[j] & mark}
                    )

                def cost(indices):
                    return sum(raw["classes"][a][3] for a in indices)

                self.assertEqual(list(map(cost, hits)), case["separate"])
                self.assertEqual(cost(set.intersection(*hits)), case["shared_all"])
                self.assertEqual(cost(set.union(*hits)), case["union"])

    def test_closure(self):
        raw = json.loads(w.RECORD.read_text())["summaries"]["five"]
        table = saved("proof")
        self.assertEqual(len(table["interrupted"]), 7)
        self.assertEqual(len(table["selection_names"]), 3)
        for j, k in enumerate(w.MODE):
            outcomes = table["tables"]["five"][k]["outcomes"]
            for rec in outcomes:
                c = rec["edit"]
                choose = (31 ^ c) | (c << 5)
                expected = sum(a[3] for a in raw["classes"] if a[j] & choose)
                self.assertEqual(rec["union"], expected)
                self.assertLessEqual(max(rec["separate"]), expected)
        self.assertEqual([outcomes[i]["union"] for i in (0, -1)], raw["summary"][1:3])


class SuccessiveRequests(TestCase):
    def test_degree_thirteen_forced_premium(self):
        # Exhaust the two residual rosters allowed by the degree proof.
        # The second is a relaxation, without an assertion of realizability.
        menu = saved("places")["checks"][0]["menu"]
        labels = sorted("ABEJKQV")

        def partitions(names, blocks):
            if not names:
                yield blocks
                return
            a, *tail = names
            yield from partitions(tail, [*blocks, a])
            for i, block in enumerate(blocks):
                yield from partitions(tail, [*blocks[:i], block + a, *blocks[i + 1 :]])

        for name in "AB":
            menu["O1"] = ["EKQ", "EKV", name + "QV"]

            def legal(block, tags):
                return all(
                    any(set(block).isdisjoint(t) for t in menu[tag]) for tag in tags
                )

            early = ["O1", "O11"]
            late = early + ["T"]
            X = [p for p in partitions(labels, []) if all(legal(b, early) for b in p)]
            Y = [p for p in X if all(legal(b, late) for b in p)]
            self.assertEqual(min(map(len, X)), 3)
            self.assertEqual(min(map(len, Y)), 4)
            self.assertEqual(
                min(
                    len(y)
                    for x in X
                    if len(x) == 3
                    for y in Y
                    if all(any(set(b) <= set(a) for a in x) for b in y)
                ),
                5,
            )

    def test_exact_policies(self):
        # Treat complete sets of selected triples as actions. Their complement
        # is the block of possible losses tolerated by that action.
        for mark, record in zip(
            saved("places")["checks"], saved("feedback")["installations"], strict=True
        ):
            physical = record["places"]
            types = record["types"]
            sets = {}
            rooms = {}
            for task in range(1, 32):
                choices = [
                    mark["menu"][t] for j, t in enumerate(types) if (task >> j) & 1
                ]
                distinct = {
                    sum(1 << j for j, s in enumerate(physical) if s not in "".join(L))
                    for L in product(*choices)
                }
                sets[task] = distinct
                limit = (1 << len(physical)) - 1
                best = {0: 0}
                for item in distinct:
                    best.update(
                        {
                            b | item: min(best.get(b | item, 20), c + 1)
                            for b, c in sorted(best.items(), key=lambda e: -e[1])
                        }
                    )
                rooms[task] = best[limit]
            self.assertEqual(len(record["proper"]), 180)
            self.assertEqual(len(record["strict"]), 8 if mark["marks"] == 13 else 0)
            self.assertTrue(all(c == b + 1 for (_, _, _, b, c), _ in record["strict"]))
            for x, y, a, b, c in record["proper"]:
                self.assertEqual((rooms[x], rooms[y]), (a, b))
                self.assertLessEqual(b, c)
            # Check every reported strict obstruction by independent cover
            # tests on all ways of retaining the later optimal actions.
            for row, blocks in record["strict"]:
                x, y, a, b, c = row
                self.assertEqual(len(blocks), a)
                self.assertEqual(sum(blocks), limit)
                self.assertTrue(all(any(v & k == k for v in sets[x]) for k in blocks))
                sets_y = {
                    j
                    for j in sets[y]
                    if not any(j != k and j & k == j for k in sets[y])
                }
                sets_x = {
                    j
                    for j in sets[x]
                    if not any(j != k and j & k == j for k in sets[x])
                }

                # Each terminal action can serve a single earlier block. In
                # aggregate the union of the intersections must be full.
                def union(seq):
                    z = 0
                    for i in seq:
                        z |= i
                    return z

                for X in combinations(sets_x, a):
                    if union(X) != limit:
                        continue
                    hits = {0}
                    for _ in range(b):
                        hits = {h | (i & j) for h in hits for i in X for j in sets_y}
                    self.assertNotIn(limit, hits)
