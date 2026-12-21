"""Independent certificate checks for the eight Campaign XXVIII history panels."""

import unittest
from collections import Counter
from fractions import Fraction
from functools import cache, reduce
from itertools import combinations, product
from math import comb
from operator import and_

from composition.campaign28 import ARCHIVE
from composition.twentyeight import chiral, eml, marks, packing, pascal, witness
from composition.twentyeight.common import XXIV, get


@cache
def record(name):
    return get(name, ARCHIVE)


@cache
def direct(a, b, j, p):
    def coefficient(i):
        num = sum(
            comb(j + k - 1, k) * comb(j + i - k - 1, i - k) * a**k * b ** (i - k)
            for k in range(i + 1)
        )
        return Fraction(num, 6 ** (2 * j + i))

    raw = [coefficient(i) for i in range(j + 1)]
    while any(v.denominator % p == 0 for v in raw):
        raw = [p * x for x in raw]
    return raw


def residue(v, p):
    return (v.numerator * pow(v.denominator, -1, p)) % p


def changed(a, b, u, v, j, p, k, d):
    x, y = (6**d * a, 6**d * b)
    f = direct(x, y, j, p)
    g = direct(x + 6 ** (k + d) * u, y + 6 ** (k + d) * v, j, p)
    return tuple(residue((n - m) / p ** (k + d - 1), p) for m, n in zip(f[1:], g[1:]))


class History28(unittest.TestCase):
    def test_jets_from_binomial_coefficients(self):
        data = record("jets")
        self.assertEqual(
            (len(data["cases"]), len(data["strict"]), data["prior"]), (1042, 77, 1056)
        )
        for r in data["choices"]:
            self.assertEqual({(u % 2, v % 2) for u, v in r["digits"]}, {(0, 0), (1, 1)})
            for p, results in zip((2, 3), r["check"]):
                for phase, cells in (
                    ("early", [[t] for t in r["before"]]),
                    ("late", r["after"]),
                ):
                    for k, fee in enumerate(results[phase][1], 1):

                        def images(rows, q, k=k, p=p, r=r):
                            return {
                                tuple(
                                    residue(x, p**q)
                                    for x in direct(*t, r["j"], p)[1 : k + 1]
                                )
                                for t in rows
                            }

                        if fee:
                            self.assertFalse(
                                images(cells[0], fee) & images(cells[1], fee)
                            )
                        if not fee or fee > 1:
                            q = fee - 1 if fee else 30
                            self.assertTrue(images(cells[0], q) & images(cells[1], q))
            self.assertEqual(r["check"][0]["early"][0][1], 1)
            self.assertEqual(r["check"][0]["late"][1][1], r["check"][0]["late"][1][2])

    def test_witness_adaptivity(self):
        # Even with free late parity one physical question can be much weaker than
        # an index of all final responses. Resolve this literal cell from fractions.
        rows = []
        for pool, bits, early, final, q, (u, v, d) in witness.physical(-2, -1, 3, 1):
            if pool[0]:
                continue
            x, y = ((-2 + 6 * u) * 6**d, (-1 + 6 * v) * 6**d)
            self.assertEqual(q, residue(direct(x, y, 3, 2)[2], 2))
            self.assertEqual(
                final, tuple(zip(*(changed(-2, -1, u, v, 3, p, 1, d) for p in (2, 3))))
            )
            rows.append((bits, final[0], q))
        self.assertEqual(len({v for b, v, q in rows}), 2)

        def can(S, d):
            if len({v for b, v, q in S}) <= 1:
                return True
            return bool(
                d
                and any(
                    all(
                        can([r for r in S if bool(r[0] & t) == k], d - 1)
                        for k in (0, 1)
                    )
                    for t in (1, 2, 4)
                )
            )

        for d in (2, 3):
            self.assertEqual(
                all(can([r for r in rows if r[2] == q], d) for q in (0, 1)), d == 3
            )
        data = record("witness")
        size = Counter()
        for rec in data["records"]:
            for (eq, (index, adaptive, fixed)), n in rec["prices"]:
                self.assertEqual(adaptive, fixed)
                self.assertLessEqual(max(index), 2)
                size[eq] += n
        self.assertEqual(size, {0: 60816, 1: 18336})
        self.assertEqual(
            Counter(item["fees"][0][1][2] for item in data["actions"]), {1: 31, 2: 46}
        )

    def test_affine_cell_physical_prices(self):
        # Post hoc structural test. Include every affine parity support
        # and every possible equality between the two response menus.
        n = 0
        for size in (1, 2, 4):
            for support in combinations(range(4), size):
                for early in range(5):
                    for kind, q0, q1 in product((0, 1), (0, 1), (0, 1)):
                        rows = []
                        for m in support:
                            late = m if kind else m.bit_count() % 2
                            rows.extend(
                                ((m, early, early, q0), (4 + m, early, late, q1))
                            )
                        (idx, a, f), _ = witness.game(witness.canon(rows))
                        self.assertEqual(a, f)
                        # The artificial fifth symbol tests the need for the
                        # top primitive row when the undilated response is nonzero.
                        self.assertEqual(
                            max(idx) > 2, bool(kind and size == 4 and early == 4)
                        )
                        n += 1
        for q0, q1, q2 in product(range(2), repeat=3):
            for u, v, w in product(range(3), repeat=3):
                rows = [(0, u, u, q0), (3, v, v, q1), (4, u, w, q2), (7, v, w, q2)]
                (idx, a, f), _ = witness.game(witness.canon(rows))
                self.assertEqual(a, f)
                self.assertLessEqual(max(idx), 2)
                n += 1
        self.assertEqual(n, 656)

    def test_pascal_cofactors_on_extension_points(self):
        data = record("pascal")
        self.assertEqual(data["control"], [[-1, 267987], [0, 2738]])
        self.assertEqual(data["finite"], [[3172608, 1187, 457332, 164, 1252856, 438]])
        for key in ("basic", "cone"):
            info = data[key]
            self.assertFalse(info["zero"])
            for p, det in zip(pascal.HELD, info["held"], strict=True):
                x = list(p)
                x[0] += info["shift"] + info["slope"] * sum(x[1:])
                mu = pascal.old.args(x, pascal.old.ORDER)
                M = pascal.old.native_rows(mu)
                for col in zip(*M):
                    self.assertEqual(
                        sum(
                            (-1) ** i * a * b for i, (a, b) in enumerate(zip(col, det))
                        ),
                        0,
                    )
                self.assertEqual(pascal.old.det(M[:-1]), det[-1])
            for values, coeffs in info["counts"]:
                self.assertEqual(sum(values[:3]), comb(52, 4))
                self.assertEqual(values[1], 0)
                if key == "cone":
                    self.assertEqual(coeffs[:3], values[:3])
                    self.assertEqual(coeffs[0] * coeffs[2], 0)
                else:
                    self.assertTrue(values[0] * values[2])
        self.assertEqual([x["data"]["cuts"].count(0) for x in data["odd"]], [0, 1, 1])
        self.assertEqual(sum(t[-1] for t in data["exchange"]["cases"]), 37)
        for (_, predicted), (z, g, k, n, missing) in data["exchange"]["examples"]:
            rows = pascal.old.native_rows((1, 1, 1, 1))
            rows[z] = pascal.old.base((1, 1, 1, 1))[g][k]
            zeros = [
                i for i in range(25) if not pascal.old.det(rows[:i] + rows[i + 1 :])
            ]
            self.assertEqual((zeros, not missing), (missing, predicted))

    def test_chiral_magnus_selection(self):
        data = record("chiral")
        tr = data["braid"]["commutator"]
        self.assertEqual(tr[1], [[[0, 0, 1, 1], -6, 0], [[0, 1, 0, 1], 6, 0]])
        self.assertEqual(
            data["prices"]["decision"]["magnus"]["unseen"], [[2, 3], [6, 7], [10, 11]]
        )
        self.assertEqual(data["prices"]["counts"]["magnus"]["optimum"], [9, [39]])
        masks = get("phase")["probe"]["records"]
        for i in (0, 39):
            (a, b, _, place, t), _cost, v, windows = data["rows"][i]
            # No inverse letters or multiple lifts in these two probes.
            self.assertEqual((a, b), (1, 2))

            def coeff(word, place=place, t=t):
                seq = [(word >> q) & 1 for q in range(8)]
                if place >= 0:
                    seq.insert(place, 2)
                return sum(
                    any(list(w[j:] + w[:j]) == t for j in range(len(t)))
                    for w in combinations(seq, len(t))
                )

            self.assertEqual(windows, [sum(coeff(w) for w in m) for m in masks])
            for n in range(256):
                w = tuple(b if n >> j & 1 else a for j in range(8))
                values = chiral.traces(chiral.old.mark(w, place), ("",))
                self.assertEqual(coeff(n), values.get(tuple(t), 0))
            self.assertEqual(len(set(v[::2])), 2 if i == 0 else 6)
        self.assertEqual(data["best"], [8, 0, [192, 196]])

    def test_chiral_minimal_degrees(self):
        x, y = record("chiral")["thresholds"]
        self.assertEqual(x["values"], [296, 304, 297, 305] * 3)
        self.assertEqual(x["windows"], [4, 4])
        self.assertEqual(y["windows"], [-5730, -6151])

        def exact(mask):
            bits = [(mask >> j) & 1 for j in range(8)]
            # Reverse scan. At a selected one, the negative binomial
            # coefficient uses only the zero bits strictly to its right.
            z = 0
            v = 0
            for bit in reversed(bits):
                if bit:
                    v -= comb(z + 6, 7)
                else:
                    z += 1
            return v

        self.assertEqual([exact(1 << j) for j in (0, 3, 5, 7)], [-1716, -120, -8, 0])
        self.assertEqual(sum((-1) ** m.bit_count() * exact(m) for m in range(256)), 1)
        remaining = [
            [m for m in row if m % 2 == 0] for row in get("phase")["probe"]["records"]
        ]
        self.assertEqual(
            [(len(r), sum(exact(m) for m in r)) for r in remaining],
            [(22, -1048), (22, -1084)],
        )
        for i, v in enumerate(y["values"]):
            self.assertEqual(
                v, y["values"][0] - [0, 1596, 3312][i // 4] - 8 * ((i // 2) % 2) - i % 2
            )
        self.assertEqual(len(set(y["values"])), 12)

    def test_marks_delayed_hold(self):
        data = record("marks")
        self.assertEqual((len(data["rejected"]), data["events"]), (24, 2201))
        for item in data["cases"]:
            for a, b, c, d in item["bills"]:
                self.assertEqual((a, c), (b, d))
        self.assertEqual(
            Counter(t["bills"][-1][3] - t["bills"][-1][1] for t in data["cases"]),
            {1: 75, 2: 2},
        )
        # At depth two even a reset before every second count uses only one.
        # Enumerate all such pairs with causal release instead of a reset DP.
        _refs, jobs = marks.prepare()
        case = next(t for t in data["cases"] if t["history"] == 114)
        trial = jobs[case["trial"]]
        states, digit, _ = trial[0]
        self.assertTrue(all(j[1] == digit for j in trial))
        answers = []
        for mask in range(1, 2 * digit):
            groups = Counter()
            for i, k in enumerate(states):
                groups[(mask & k).bit_count()] |= 1 << i
            answers.append(list(groups.values()))

        def done(s, r):
            return any(not s & ~x for x in trial[r][2])

        @cache
        def fee(s, r, live, d):
            if r == 2 and done(s, 3):
                return max(fee(s, q, live, d) for q in (0, 1))
            if r < 2 and done(s, r):
                return 0
            if not d:
                return 999
            best = fee(s, r, 0, d) if live else 999
            for mask, groups in enumerate(answers, 1):
                cost = mask.bit_count() + live
                if cost >= best or not live and mask & digit:
                    continue
                if d == 1:
                    if all(done(s & h, r) for h in groups):
                        best = cost
                else:
                    best = min(
                        best,
                        cost + max(fee(h & s, r, live, d - 1) for h in groups if s & h),
                    )
            return best

        self.assertEqual(fee((1 << len(states)) - 1, 2, 1, 2), case["bills"][1][3])
        self.assertEqual(case["bills"][1][3], 10)

    def test_packing_chart_commit(self):
        data = record("packing")
        self.assertEqual(data["extended"][2], [1734, 143621, 119, 137629, 878])
        old = get("packing", XXIV)
        row = next(t for t in old["rows"] if t["joint"])
        costs = [[0] * 47 for _ in range(47)]
        for (i, j), r in zip(combinations(range(47), 2), row["costs"], strict=True):
            costs[i][j] = costs[j][i] = r[row["winner"]] - min(r)
        # Honest policies with row observations forbidden before choosing
        # and chart questions forbidden afterwards.
        for t, price in (([0, 2, 4], None), ([0, 14, 22], 40)):
            probes = packing.old.old.physical(
                [v for i, v in enumerate(old["keys"]) if i not in t]
            )
            replies = packing.old.old.states(t, costs, 0)
            first = packing.old.old.first(replies)

            def meet(s, V):
                return reduce(and_, (v for j, v in enumerate(V) if s >> j & 1))

            if price is None:
                self.assertTrue(any(not meet(b, first) for b in probes[:6]))
                continue

            @cache
            def optimum(s, chosen, first=first, probes=probes, replies=replies):
                best = 9999
                if chosen < 0:
                    for j in range(3):
                        if meet(s, first) >> j & 1:
                            best = min(best, optimum(s, j))
                elif meet(s, replies) & (7 << (3 * chosen)):
                    return 0
                for m in probes[:6] if chosen < 0 else probes[6:]:
                    a, b = m & s, s & ~m
                    if a and b:
                        c = min(packing.old.old.fee(u, probes) for u in (a, b))
                        best = min(best, c + max(optimum(u, chosen) for u in (a, b)))
                return best

            self.assertEqual(optimum(packing.F, -1), price)
            j = next(
                new[2] for joint, key, old, new in data["ids"] if joint and key == t
            )
            self.assertEqual([u[0] for u in data["reports"][j]["traces"]], [40, 52, 85])

    def test_stock_signed_consumption(self):
        data = record("stock")
        self.assertEqual(
            data["result"]["drop"], {"ready": 4, "outside": 1522, "span": 180}
        )
        self.assertEqual(
            data["result"]["wins"], {"literal/1": 536, "literal/0": 180, "two/2": 2}
        )
        proof = data["result"]["examples"]["two/2"][0]
        size = 25
        dead = set()
        for i, (op, (parents, n)) in enumerate(
            zip(proof["steps"], proof["uses"], strict=True)
        ):
            side = Counter()
            for sign, key in ((1, "required_terms"), (-1, "produced_terms")):
                for t in op[key]:
                    for j, k in t["entries"]:
                        side[j] += sign * k
                    size -= sign
            self.assertFalse(any(side.values()))
            self.assertEqual(n, size)
            for (p, j), t in zip(parents, op["required_terms"], strict=True):
                self.assertNotIn((p, j), dead)
                dead.add((p, j))
                if p >= 0:
                    self.assertLess(p, i)
                    self.assertEqual(t, proof["steps"][p]["produced_terms"][j])
                else:
                    self.assertEqual(j, t["column"])
        self.assertEqual(max(proof["heights"]), 31)
        self.assertEqual(data["logs"][-1], ["two/2", [[0, 1], [7, 8]]])

    def test_eml_operation_graph(self):
        data = record("eml")
        self.assertEqual((data["bill"], data["cold"]), ([7284, 1276], [9444, 1516]))
        self.assertEqual(
            Counter((z["blocks"], z["saving"]) for z in data["rows"]),
            {(1, 0): 107, (2, 36): 65, (2, 0): 64, (3, 0): 24},
        )
        X, *_ = eml.prior.prior.prior.old.prior.walsh_data()
        for r in data["rows"]:
            if r["blocks"] == 3:
                e = r["edits"]
                for i, w in enumerate(r["holes"], 1):
                    bad = e[i:] if w else e[:i]
                    self.assertTrue(
                        all(
                            {X[u][a] * X[u][b] for u in bad} == {-1, 1}
                            for a, b in combinations(range(16), 2)
                        )
                    )

        def replay(e, graph, cold=False):
            # Verify gate templates without expanding exponentials numerically.
            one = 16 if cold else 32
            gates = {i + one + 1: tuple(op) for i, op in enumerate(graph["code"])}
            values = {i: i + 11 for i in range(16)}

            def output(y):
                return sum(values[u] * X[i][y] for i, u in enumerate(inputs))

            inputs = list(range(16))
            if not cold:
                values.update({16 + q: output(q) for q in range(16)})
            for t, (x, start, end, i) in enumerate(graph["owner_spans"]):
                self.assertEqual(gates[x], (-1, e[t]))
                self.assertEqual(x, one + start)
                values[x] = 40 + t
                inputs[i] = x
            for y, x, s, h, v in graph["arithmetic"]:

                def pair(t, a):
                    self.assertEqual(gates[t][0], a)
                    return gates[t][1]

                def exp(t):
                    self.assertEqual(gates[t][1], one)
                    return gates[t][0]

                self.assertEqual(exp(pair(pair(exp(pair(h, one)), one), x)), x)
                l, r = (x, h) if s == 1 else (h, x)
                self.assertEqual(exp(pair(exp(pair(v, l)), r)), y)
                values[v] = values[y] + s * values[x]
            self.assertEqual(graph["roots"][:16], inputs)
            self.assertEqual(
                [values[u] for u in graph["roots"][16:]], [output(q) for q in range(16)]
            )

        replay([], data["init"], True)
        for e, p, q, k, graph in data["examples"].values():
            replay(e, graph)
            self.assertEqual(graph["peak"], 36)
