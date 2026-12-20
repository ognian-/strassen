"""Independent finite checks for the eight Campaign XXVII history panels."""

import unittest
from collections import Counter
from fractions import Fraction
from functools import cache, reduce
from itertools import combinations, product
from math import gcd
from operator import and_

from composition.campaign27 import ARCHIVE
from composition.twentyseven import chiral, eml, jets, packing, pascal, stock, witness
from composition.twentyseven.common import XXV, get


@cache
def record(name):
    return get(name, ARCHIVE)


def direct(a, b, j, p, k, t, d):
    q = p ** (k + d)
    mul = p**d
    u, v = t
    old = jets.prior.old.old
    f = old.inverse(a * mul, b * mul, j)
    g = old.inverse(a * mul + u * q, b * mul + v * q, j)
    h = old.profile(f, p)[-1]
    result = []
    for i, (x, y) in enumerate(zip(f, g)):
        if not i:
            continue
        z = Fraction((y - x) * p**h, 6 ** (2 * j + i) * (q // p))
        result.append(z.numerator * pow(z.denominator, -1, p) % p)
    return tuple(result)


def freeze(t):
    return tuple(map(freeze, t)) if isinstance(t, list) else t


class History27(unittest.TestCase):
    def test_pascal_native_erasure(self):
        from math import comb

        data = record("pascal")["native"]
        self.assertEqual(len(data["certificates"]), 25)
        self.assertEqual(sorted(data["path"]), list(range(24)))
        self.assertTrue(all(data["prefixes"][:-1]))
        self.assertEqual(data["prefixes"][-1], 0)
        for m in (1, 2, 193):
            mu = (m,) * 4
            M = pascal.native_rows(mu)
            if m <= 2:
                # Count the original full words with no column-factor simplification.
                literal = [[0] * 24 for _ in range(25)]
                for w in pascal.old.old.old.words(mu):
                    i = pascal.ORDERS.index(tuple(dict.fromkeys(w)))
                    for j, (g, k) in enumerate(data["cells"]):
                        a, b = pascal.PAIRS[g]
                        literal[j][i] += int(4 * w[a] + w[b] == k)
                    for j, p in enumerate(data["letters"]):
                        literal[23 + j][i] += chiral.prior.row(
                            pascal.D, tuple(p[x] for x in w[:4]), 2
                        )[2]
                for i, row in enumerate(literal):
                    self.assertTrue(
                        all(
                            x * M[0][data["path"][0]] == y * literal[0][data["path"][0]]
                            for x, y in zip(row, M[i])
                        )
                    )
            for i, (start, pre, c) in enumerate(data["certificates"]):
                self.assertEqual((len(pre), len(c)), (start - 1, 49))
                self.assertTrue(all(pre) and all(t * c[0] > 0 for t in c))
                x = (
                    pre[m - 1]
                    if m < start
                    else sum(v * comb(m - start, j) for j, v in enumerate(c))
                )
                self.assertEqual(x, pascal.det(M[:i] + M[i + 1 :]))
        self.assertEqual(max(t[0] for t in data["certificates"]), 20)
        self.assertTrue(all(len(v) == 25 and all(v) for _, v in data["sample"]))
        # All 330 sorted positive contents with maximum multiplicity at most eight.
        for gaps in pascal.points(7):
            M = pascal.native_rows(pascal.args(gaps, pascal.ORDER))
            dec = pascal.old.old.old.reduction(list(zip(*M[:-1])))
            self.assertEqual(len(dec), 24)
            self.assertTrue(all(pascal.old.old.old.recover(dec, M[-1])))

    def test_pascal_prior_screen(self):
        self.assertEqual(legacy_sweep(), 0)

    def test_jets_from_unreduced_rationals(self):
        for j, p in ((3, 2), (11, 2), (31, 2), (39, 2), (41, 2), (9, 3), (27, 3)):
            for a, b in ((-6, -10), (4, 6), (15, 12), (9, 7), (-8, 0), (13, -1)):
                for k, same in product((1, 5), (False, True)):
                    values = {
                        direct(a, b, j, p, k, (u - p, v - p), d)
                        for u, v, d in product(range(p), range(p), range(2))
                        if u == v or not same
                    }
                    h = next(h for h in range(j + 1) if len({t[:h] for t in values}) == len(values))
                    self.assertEqual(h, jets.rule(a, b, j, p, k, same))
        self.assertEqual(record("jets")["exposed"], 1056)

    def test_witness_dilation_cells(self):
        for a, b, j, k, h, same, classes in ((0, 1, 9, 1, 2, False, 4), (-2, 2, 3, 1, 3, True, 3)):
            A, B = witness.prior.old.prior.tangent(a, b, j)
            c = gcd(*A, *B)
            cells = {}
            for u, v, d in product(range(-3, 4), range(-3, 4), range(2)):
                if same and u != v:
                    continue
                key = tuple(((x * u + y * v) // c) % 6**k for x, y in zip(A, B))[:h]
                target = []
                for p in (2, 3):
                    r = 6 // p
                    z = r ** (k + d)
                    target.append(direct(a * r**d, b * r**d, j, p, k, (u * z, v * z), d))
                actual = tuple(zip(*target))
                self.assertEqual(actual, witness.changed(a, b, j, k, (u, v), d))
                cells.setdefault(key, set()).add(actual[:h])
            self.assertEqual(max(map(len, cells.values())), classes)
        data = record("witness")
        self.assertEqual(data["global_masks"], [128, 224])
        good = set(range(8))
        sizes = Counter()
        for row in data["actions"]:
            for bit, options, n, masks in row["posterior"]:
                good.intersection_update(masks)
                sizes[bit, n] += 1
                self.assertEqual(len({(tuple(t), freeze(q)) for t, c, q in options}), n)
        self.assertEqual(good, {3, 7})
        self.assertEqual(sizes[0, 4], 30)

    def test_marks_two_count_exhaustion(self):
        data = record("marks")
        self.assertEqual((len(data["failed"]), data["events"], len(data["cases"])), (24, 2201, 154))
        # Two resets cannot bind for two questions. Compute every possible second action directly.
        for test in (False, True):
            row = next(
                t for t in data["reports"] if t["digit"] == 128 and bool(t["paths"][1]) == test
            )
            pool = row["states"]
            claims = row["goals"]
            masks = []
            for m in range(1, 256):
                children = [0] * 9
                for i, z in enumerate(pool):
                    children[(m & z).bit_count()] |= 1 << i
                masks.append([h for h in children if h])

            def wins(t):
                return any(t & ~g == 0 for g in claims)

            @cache
            def latter(t):
                if wins(t):
                    return 0
                return min(
                    (
                        u.bit_count()
                        for u, blocks in enumerate(masks, 1)
                        if all(wins(t & h) for h in blocks)
                    ),
                    default=999,
                )

            price = min(
                m.bit_count() + max(latter(h) for h in blocks) for m, blocks in enumerate(masks, 1)
            )
            self.assertEqual(
                price if price < 999 else None, row["paths"][1][0][2] if test else None
            )
        self.assertEqual(
            Counter(next(i for i, v in enumerate(t, 1) if v >= 0) for _, t in data["combined"]),
            {2: 12, 3: 61, 4: 4},
        )

    def test_packing_three_word_geometry(self):
        for n in range(1, 6):
            H = range(1 << n)
            balls = [{y for y in H if (x ^ y).bit_count() <= 1} for x in H]
            for a, b, c in combinations(H, 3):
                radius = max((a ^ b).bit_count(), (a ^ c).bit_count(), (b ^ c).bit_count())
                self.assertEqual(bool(balls[a] & balls[b] & balls[c]), radius <= 2)
        data = record("packing")
        self.assertEqual([len(data[k]) for k in ("exact", "reports", "extra")], [113, 4185, 1890])
        self.assertEqual(
            data["all_pairs"]["adaptive"],
            [[73005, 55, 1890], [98136, 70, 1890], [150875, 111, 1890]],
        )

    def test_packing_independent_wrong_answer_cap(self):
        data = record("packing")
        prior = get("packing", XXV)
        triple = data["controls"][0][1]
        keys = [v for i, v in enumerate(prior["keys"]) if i not in triple]
        scores = prior["tables"][0]["cases"][0][1][0]["values"]
        tests = packing.old.physical(keys)

        @cache
        def can(clean, spent, left):
            pool = clean | spent
            if reduce(and_, (v for i, v in enumerate(scores) if pool >> i & 1)):
                return True
            for z in tests:
                A = pool & z
                B = pool ^ A
                if not A or not B:
                    continue
                f = min(packing.old.fee(A, tests), packing.old.fee(B, tests))
                if (
                    f <= left
                    and can(clean & A, (spent & A) | (clean & B), left - f)
                    and can(clean & B, (spent & B) | (clean & A), left - f)
                ):
                    return True
            return False

        bound = data["reports"][0]["adaptive"][2][0]
        self.assertTrue(can((1 << 44) - 1, 0, bound))
        self.assertFalse(can((1 << 44) - 1, 0, bound - 1))

    def test_pascal_common_integer_basis(self):
        data = record("pascal")
        cert = data["certificate"]
        self.assertEqual(cert["counts"], [[-1, 267987], [0, 2738]])
        small = pascal.evaluate(pascal.CELLS, pascal.ORDER, 5, pascal.SPEC, False)
        self.assertEqual(small["profile"], cert["profile"][:6])
        for mu in ((1, 1, 1, 1), (1, 3, 1, 2), (2, 2, 2, 2)):
            M = [[0] * 24 for _ in range(24)]
            for w in pascal.old.old.old.words(mu):
                i = pascal.ORDERS.index(tuple(dict.fromkeys(w)))
                for t, (pair, k) in enumerate(pascal.CELLS):
                    a, b = pascal.PAIRS[pair]
                    M[t][i] += int(4 * w[a] + w[b] == k)
                seq = tuple(pascal.PERM[t] for t in w[:4])
                M[-1][i] += chiral.prior.row(pascal.D, seq, 2)[2]
            self.assertEqual(M, pascal.raw(mu))
            self.assertNotEqual(pascal.det(M), 0)
        failed = data["failure"]
        v = failed["kernel"]
        self.assertEqual(
            [i for i, row in enumerate(pascal.unit()) if sum(x * y for x, y in zip(v, row))], [0]
        )
        self.assertEqual(min(len(r[-1]) for r in data["current"]), 4)
        self.assertTrue(all(set(t["deleted"]) == {38} for t in data["checks"]))

    def test_chiral_trace_and_phase(self):
        data = record("chiral")
        self.assertEqual(
            data["action"],
            dict((k, [[list(w), z] for w, z in im]) for k, im in chiral.verify().items()),
        )
        for w in ((1, 2, -1, -2), (2, -1, 2, 2, -1), (1, -1, 1, 2)):
            for prefix in ((1,), (-2,), (-2, 1)):
                z = prefix + w + chiral.inverse(prefix)
                self.assertIsNone(chiral.contrast(w, z, chiral.NAMES, True))
            for name in chiral.NAMES:
                self.assertIsNone(chiral.contrast(w, chiral.action(name, w), chiral.NAMES, True))
        self.assertEqual(len(data["braid"]["checks"]), 12)
        for t in data["orders"]:
            self.assertEqual(t["stats"]["1/8"]["total"], [154, 108, 104])
            self.assertEqual(t["stats"]["0/8"]["total"], [12, 12, 4])
            v = next(r for r in t["records"] if r[:6] == [0, 8, 1, 2, 3, 0])
            self.assertEqual(v[6], 72)
            self.assertEqual(v[7][1] - v[7][0], 8 * 576)
            self.assertEqual(v[7][2] - v[7][0], 10)
            for k, law in t["actions"].items():
                self.assertTrue(
                    all(
                        w[3]
                        == w[0] - sum(law[str(1 << i)][0] for i in range(4) if int(mask) >> i & 1)
                        for mask, w in law.items()
                    )
                )

    def test_stock_inventory_and_protected_return(self):
        s = record("stock")
        self.assertEqual(s["schedules"], [[[1, 2, 3, 0], 4]])
        self.assertEqual(s["result"]["winners"], [])
        rows = s["result"]["counts"]
        self.assertEqual(sum(r.get("offered", 0) for r in rows.values()), 2)
        for row in s["result"]["rejected"]["YQ-AZ"]:
            ops = (*freeze(row["splits"]), *freeze(row["special"]), freeze(row["merge"]))
            self.assertEqual(stock.rule(ops[-1]), stock.rule(freeze(row["reverse"])))
            pool = Counter(freeze(row["live"]))
            for before, after in ops:
                pool.subtract(before)
                pool.update(after)
            pool.subtract(freeze(row["goals"]))
            self.assertEqual(sorted((-pool).items()), list(map(tuple, freeze(row["absent"]))))
        for q in get("stock")["result"]["samples"]["Q"]:
            self.assertEqual(max(q["heights"]), 32)
            self.assertEqual([j for _, j in q["uses"]], q["heights"])

    def test_eml_owners_and_signed_identities(self):
        data = record("eml")
        self.assertEqual(Counter(len(x["plan"]) for x in data["rows"]), {1: 107, 2: 129, 3: 24})
        for edit, cuts, plans in data["examples"].values():
            for (i, k, j, s), plan in zip(cuts, plans):
                code = [None] * 33 + plan["code"]
                self.assertEqual(len(plan["owners"]), k - i)
                end = len(code)
                last = [0] * end
                for u, op in enumerate(code[33:], 33):
                    if op[0] >= 0:
                        for t in op:
                            last[t] = u
                for t in plan["roots"]:
                    last[t] = end
                heights = [
                    sum(a <= t <= b for a, b in enumerate(last))
                    + sum(a + 32 <= t <= b + 32 for r, a, b, _ in plan["owners"])
                    for t in range(32, end + 1)
                ]
                self.assertEqual(max(heights), 36)
                self.assertEqual(heights[-1], 32)
                self.assertEqual(plan["gates"], 162 + 74 * (k - i))
                for y, x, c, h, z in plan["arithmetic"]:
                    # Verify H(x)=L(E(x,X(x))) by following the actual gate links.
                    self.assertEqual(code[h], [32, h - 1])
                    self.assertEqual(code[h - 1], [h - 2, 32])
                    self.assertEqual(code[h - 2], [32, h - 3])
                    self.assertEqual(code[h - 3], [x, h - 4])
                    self.assertEqual(code[h - 4], [x, 32])
                    p, q = (x, h) if c == 1 else (h, x)
                    self.assertEqual(
                        code[z - 3 : z + 1], [[y, 32], [q, z - 3], [z - 2, 32], [p, z - 1]]
                    )
        X, *_ = eml.prior.prior.old.prior.walsh_data()
        self.assertEqual(eml.patch(X, (5, 2, 13, 9), 0, 1)["peak"], 37)


@cache
def legacy_normals(mu):
    entries = get("chiral", XXV)["bridge"][0]["cells"]
    tabs = pascal.base(mu)
    M = [tabs[i][k] for i, k in entries]
    support = pascal.old.old.old.reduction(M)
    if len(support) < 23:
        return None
    h = next(i for i in range(24) if i not in support)
    row = [int(i == h) for i in range(24)]
    W = M + [row]
    z = pascal.det(W)
    v = pascal.old.old.old.recover(pascal.old.old.old.reduction(W), [0] * 23 + [1])
    v = [int(x * z) for x in v]
    assert v[h] == z != 0 and all(sum(a * b for a, b in zip(w, v)) == 0 for w in M)
    # A one-letter prefix can now contribute. Keep its missing tail sum in the column factor.
    from math import prod

    Q = prod(sum(mu) - x for x in mu)
    return [
        [
            x * q * (Q // (sum(mu) - mu[p[0]]) if j == 0 else Q)
            for x, q, p in zip(v, s, pascal.ORDERS)
        ]
        for j, s in enumerate(pascal.tab(mu))
    ]


def legacy_sweep():
    forms = [(D, pos, p) for D, pos, p in product(chiral.MARKERS, range(-1, 5), pascal.ORDERS)]

    @cache
    def orientation(mu, s):
        A = legacy_normals(mu)
        if A is None:
            return 0
        T = pascal.ctable(*s)
        return sum(x * y for a, b in zip(A, T) for x, y in zip(a, b))

    baseline = {s: orientation((1, 1, 1, 1), s) for s in forms}
    good = []
    for order in pascal.ORDERS:
        selected = [s for s in forms if baseline[s]]
        for x in product((0, 50), repeat=4):
            if not selected:
                break
            m = pascal.args(x, order)
            selected = [s for s in selected if baseline[s] * orientation(m, s) > 0]
        good.extend((order, s) for s in selected)
    return len(good)
