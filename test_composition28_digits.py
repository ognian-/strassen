"""Independent checks for the eight digit and history panels of XXVIII."""

import unittest
from base64 import b64decode
from functools import reduce
from itertools import product
from operator import and_, or_
from zlib import decompress

from composition.campaign28 import ARCHIVE
from composition.twentyeight import (
    common_digits,
    digits,
    exchange,
    faces,
    harmonics,
    incidence,
    paths,
    rdic,
    union,
)
from composition.twentyeight.common import XXIV, XXV, XXVI, get


def read(key):
    return get(key, ARCHIVE)


def union_rules(j):
    # Reconstruct the vote directly in Python from the original ranks,
    # independent of the C++ owner and destination graphs.
    raw = get("harmonics", XXIV)
    menu = raw["menus"][j]
    index = [
        sum(1 << a for i, a in enumerate(menu) if m >> i & 1) for m in range(16384)
    ]
    left = [0] * len(index)
    right = left[:]
    for i, (width, data) in enumerate(raw["ranks"]):
        rank = decompress(bytes.fromhex(data))
        for d in (0, 1):
            gap = [
                ((-1) ** m.bit_count())
                * (
                    (1 << (width - rank[4 * v + d]))
                    - (1 << (width - rank[4 * v + d + 2]))
                )
                for m, v in enumerate(index)
            ]
            for k in range(14):
                b = 1 << k
                for m in range(16384):
                    if m & b:
                        gap[m] += gap[m ^ b]
            for m in range(16384):
                a, b = abs(gap[m | 4096]), abs(gap[m | 8192])
                if a < b:
                    left[m] |= 1 << (2 * i + d)
                if b < a:
                    right[m] |= 1 << (2 * i + d)
    return list(zip(left, right))


class DigitalTests(unittest.TestCase):
    def test_faces(self):
        old = read("faces")
        charts, extra, limits, _ = faces.prepare()
        self.assertEqual(len([s for s in charts if len(s) == 3]), 655)
        for k, r in zip(("low", "high", "joint"), (14, 18, 18)):
            bank = faces.precompute(k, charts, extra, limits)
            for advise in ("zero", "pair", "global", "full"):
                best, no = old[k][advise][-2:]
                self.assertEqual(
                    best["cap"], 16 if k == "low" and advise == "zero" else r
                )
                self.assertFalse(no["feasible"])
                _, domains, rows, _ = faces.instance(bank, advise, best["cap"])
                answer = bytes.fromhex(best["choice"])
                self.assertEqual(len(domains), len(answer))
                for i, j, c, b, m in rows:
                    if c < 0 or b == 1 << answer[c]:
                        self.assertTrue(m[answer[i]] >> answer[j] & 1)
            if k == "low":
                for space, row in zip(("global", "pair"), old[k]["sparse"]):
                    labels, domains, _conditions, _ = faces.instance(bank, space, 14)
                    choice = dict(zip(labels, bytes.fromhex(row[3]), strict=True))
                    self.assertEqual(
                        row[2], [[80]] if space == "global" else [[108, 161, 80]]
                    )
                    for t, v in charts.items():
                        if len(t) != 3:
                            continue
                        for hit, third in enumerate(t):
                            p = t[:hit] + t[hit + 1 :]
                            a = int(
                                third == 80 and (space == "global" or p == (108, 161))
                            )
                            if ("p", *p, a) not in choice:
                                a = 0
                            x = charts[p][0][choice["p", *p, a]]
                            y = v[0][choice["t", *t]]
                            self.assertLessEqual(
                                faces.old.revision((x,), (y,), hit)[0], 14
                            )
            else:
                self.assertEqual(len(old[k]["forced"]), 21)
        self.assertEqual(min(map(max, zip(*old["conflict"]))), 16)
        self.assertEqual(old["extra"], [17, 8, 30, 22, 13])

    def test_union(self):
        rows = read("union")["rows"]
        self.assertEqual(
            (len(rows), rows[2]["upper"], rows[8]["lower"]), (24, 17216, 2032)
        )
        for j in (7, 11):
            v = rows[j]
            self.assertEqual([v["lower"], v["upper"]], [6574, 6900])
            k = v["joint"]
            self.assertEqual(
                [len(k["cover"]), len(k["packed"]), k["images"]], [174, 174, 12588]
            )
            paid = set()
            for a, b, fees in k["packed"]:
                self.assertTrue(paid.isdisjoint(fees))
                paid.update(fees)
                self.assertTrue(set(fees) & set(k["cover"]))
            t, _ = union.old.partition(get("union", XXV)["rows"][j])
            rules = union_rules(j)
            states = union.cover(t, rules)
            self.assertEqual(sum(map(len, states.values())), 6986)
            proved = []
            for x, y, b in v["cover"]["forced"]:
                self.assertEqual(t[y | 1 << b], x)
                self.assertEqual(states[y], (256, 512, 3327))
                self.assertEqual(states[x], (260, 3327, 3835))
                proved.append(y)
            self.assertEqual(len(set(proved)), 48)
            self.assertEqual(v["cover"]["partial"]["steps"], 26 * 6900)

    def test_rdic(self):
        pred = rdic.old.old.masks(get("rdic", XXV)["keys"])
        for src, expected in zip(
            read("rdic")["panels"], ((43218, 235, 237), (52724, 240, 242))
        ):
            a = src["all"]
            self.assertEqual(
                tuple(a[k] for k in ("observations", "direct", "forced")), expected
            )
            self.assertEqual(src["optimal"]["forced"], 0)
            rows = [
                tuple(map(int, l.split()))
                for l in decompress(b64decode(a["table"]["data"])).splitlines()
            ]
            self.assertEqual(len(rows), expected[0] + expected[2])
            self.assertEqual(sum((len(r) - 8) // 3 for r in rows), a["table"]["arcs"])
            for row in rows:
                i, z, o, x = row[4:8]
                j = next(q for q in range(8, len(row), 3) if row[q] == x)
                self.assertEqual((j - 8) % 3, 0)
                c = rdic.old.fee(x, pred)
                self.assertTrue(0 < x < row[0] and x & row[0] == x)
                for k, child, t in zip(
                    (1, 0), rdic.old.children(row[:4], x), row[j + 1 : j + 3]
                ):
                    if t < 0:
                        action = -1 - t
                        ix = action if i < 0 else rdic.old.TRIPLES[i].index(action)
                        self.assertEqual(child[0], child[1 + ix])
                        continue
                    target = rows[t]
                    self.assertEqual((*child, i), target[:5])
                    if k:
                        self.assertFalse(z)
                    for h, b in enumerate((z, o)):
                        if b:
                            self.assertFalse(b & ((1 << c) - 1))
                            self.assertEqual((b >> c) & ~target[5 + h - k], 0)
            for key, idx, b0, b1, f0, f1, history, queries in a["added"]:
                self.assertEqual((b0, b1, f0, f1), (27, 21, 17, 14))
                for r, b, h in zip((0, 1), (b0, b1), history):
                    self.assertEqual(h[0], 4208)
                    actual = h[1]
                    for x, yes, fee in h[2:]:
                        self.assertEqual(rdic.old.fee(x, pred), fee)
                        actual = rdic.old.children(actual, x)[1 - yes]
                    self.assertEqual(list(actual), key)
                    self.assertEqual(sum(v[2] for v in h[2:]), 65 - b)
                x, fee, child, w0, w1 = queries[0]
                self.assertTrue(w1 <= b1 - fee < w0 <= b0 - fee)
                self.assertEqual(list(rdic.old.children(key, x)[1]), child)

    def test_harmonic_hitting(self):
        for entries in [
            [(3, 3), (5, 5), (6, 6)],
            [(1, 12), (0, 3), (1, 3)],
            [(7, 6), (4, 5), (1, 7), (0, 1)],
        ]:
            clauses = common_digits.clauses(entries)
            for j, e in enumerate(clauses):
                h = common_digits.certificate(e)[1]
                feasible = [
                    z
                    for z in range(8)
                    if not common_digits.failures([(u & z, x) for u, x in entries])[j]
                ]
                if not feasible:
                    self.assertIsNone(h)
                else:
                    best = min(v.bit_count() for v in feasible)
                    answers = [v for v in feasible if v.bit_count() == best]
                    self.assertEqual(
                        h,
                        (
                            best,
                            len(answers),
                            reduce(and_, answers),
                            reduce(or_, answers),
                            min(answers),
                        ),
                    )
        data = read("harmonics")
        six = data["six"]
        self.assertEqual((len(six["short"]), len(six["hidden"])), (49, 538))
        self.assertEqual([x[-1] for x in six["clear"]["errors"]], [3612, 118])
        for row, d in zip(six["clear"]["panels"], (11, 9)):
            self.assertEqual(
                (row[0][-1][1][0], row[1][1][1][0], row[1][-1][1][0]), (35, 21, d)
            )
            for section in row:
                for edges, value, nodes in section:
                    if value:
                        self.assertTrue(all(x & value[-1] for x in edges))
        old = get("harmonics", XXVI)["wire"]
        _, high, _ = harmonics.lattice(6)
        for i, x, hist, pairs in six["examples"]:
            family = set(old["groups"][i])
            for m, j in hist:
                self.assertEqual(x & ~high[j], m)
                self.assertIn(
                    list(harmonics.menu(m, family, harmonics.lattice(6)[0])), pairs
                )
        self.assertEqual(
            (data["seven"]["first"], data["seven"]["ambiguous"]), (435, 466)
        )
        eight = data["eight"]
        self.assertEqual(
            (len(eight["rows"]), eight["violations"], eight["ambiguous"]),
            (185, 7558, 2),
        )
        for h in eight["spectra"]:
            self.assertTrue(all(d == 1 for t, d, r in h["measure"]))
        for i in [11, 12]:
            fam = set(eight["groups"][i])
            maximal = [x for x in fam if all(x == z or x & ~z for z in fam)]
            codes = {tuple(k for k, m in enumerate(maximal) if not x & ~m) for x in fam}
            self.assertEqual(len(codes), eight["details"][i][0])

    def test_digits(self):
        old = read("digits")
        a = old["summary"]
        self.assertEqual(a[0]["impossible"][:5], [527, 61, 14, 0, 0])
        self.assertEqual(a[0]["fixed"][4][1][:2], [18, 270756])
        self.assertEqual([x[1][0] for x in a[2]["fixed"][5:9]], [7] * 4)
        self.assertEqual(old["arms"][0][-1][4][1][:2], [16, 84558168])
        self.assertEqual(old["predictions"][0][0], [4188, 10369, 4188, 10369, 0, 1100])
        self.assertEqual(
            len(decompress(bytes.fromhex(old["stream"])).split()), 14110 * 7
        )
        data, sets = digits.read(get("digits"))
        for x, j, public, flag, f, b, k, m, q, n, arm, u, v, left, right in old[
            "samples"
        ]:
            for idx, stack, menu, expected in [(k, m, u, left), (q, n, v, right)]:
                values = digits.prev.expand(sets[idx // 2][x], data[3][j])
                signal = digits.prev.signals(values, idx % 2)
                self.assertEqual(signal[stack], (tuple(f), tuple(menu)))
                self.assertEqual(digits.encode(tuple(menu)), b)
                project = idx % 2 and flag in (2, 3)
                post = digits.after(tuple(t for g, t in signal), stack, project)
                recovered = sorted(
                    [
                        list(t)
                        for t, w in post
                        for _ in range((w >> (3 * (arm - 1))) & 7)
                    ]
                )
                self.assertEqual(expected, recovered)
            self.assertNotEqual(left, right)
        for u in range(64):
            for c in range(1, 64):
                live = {x for x in range(64) if x & u == x and x & c != c}
                maxima = {x for x in live if all(x == z or x & ~z for z in live)}
                self.assertEqual(set(digits.maxima(u, c)), maxima)

    def test_incidence(self):
        data = read("incidence")
        for name, z in data.items():
            self.assertEqual(len(z["records"]), 7302 if name == "incidence" else 156)
            for info in z["catalog"]:
                for menu, p in zip([info["local"], info["all"]], info["policy"]):
                    bills = []
                    for m in product(*menu):
                        fees = [
                            incidence.route_bill(m[a - 1], m[(a | b) - 1], m[-1])
                            for a, b, c in incidence.ORDERS
                        ]
                        bills.append((tuple(map(max, zip(*fees))), reduce(or_, m)))
                    for j, r in enumerate(p["unordered"]):
                        fee = min(v[j] for v, x in bills)
                        winners = [x for v, x in bills if v[j] == fee]
                        self.assertEqual(
                            r[:4],
                            [
                                fee,
                                len(winners),
                                reduce(and_, winners),
                                reduce(or_, winners),
                            ],
                        )
            for t, flag in z["records"]:
                if flag:
                    p = z["catalog"][t]["policy"][0]
                    self.assertEqual(incidence.values(p["advised"]), [1, 1, 1])
                    self.assertEqual(incidence.values(p["late"]), [3, 2, 3])
            for i, t, bad in z["exceptions"]:
                self.assertEqual(dict(z["catalog"][t]["fixed"])[bad[0]], [4, 2, 5])

    def test_exchange(self):
        data = read("exchange")
        self.assertEqual(len(data["rows"]), 32)
        for tag, prices in (
            ("late1", [246, 18, 208]),
            ("late2", [11, 1, 8]),
            ("gap", [0, 0, 0]),
        ):
            for i, d in enumerate(prices):
                self.assertEqual(
                    min(
                        r["targets"][tag][i][0][0] - r["base"][i] for r in data["rows"]
                    ),
                    d,
                )
            for r in data["rows"]:
                case = tuple(r["case"])
                for i, z in enumerate(r["targets"][tag]):
                    for j, (price, passes, ties, work, w, bill, word, obs) in enumerate(
                        z[:2]
                    ):
                        self.assertGreater(ties, 0)
                        self.assertEqual(price, bill[i])
                        self.assertEqual(bill, exchange.travel(case, w))
                        self.assertTrue(
                            w[0] == w[-1] and w[0] not in w[1:-1] and case[3] in w
                        )
                        self.assertEqual(
                            list(
                                exchange.old.spelling(exchange.graph(case), w, case[2])
                            ),
                            word,
                        )
                        self.assertTrue(exchange.old.selections(obs)[j])
        chosen = next(x for x in data["rows"] if x["case"] == [0, 1, 0, 106])
        self.assertEqual(chosen["targets"]["late2"][0][0][5], [375, 11, 348, 16])
        self.assertEqual(chosen["targets"]["late1"][0][0][5], [610, 28, 548, 34])
        self.assertEqual(
            sum(
                price["targets"]["gap"][0][1][0] == price["base"][0]
                for price in data["rows"]
            ),
            26,
        )

    def test_paths(self):
        proof = read("paths")
        for k, r in enumerate(proof["rows"]):
            frames = paths.old.catalog()[k // 2, 5]
            self.assertEqual(r["edges"], [12, 18, 33])
            self.assertIn([5, 18], r["incompatible"])
            self.assertNotEqual(frames[1]["goals"], frames[4]["goals"])
            self.assertEqual(frames[1]["labels"], frames[4]["labels"])
            self.assertEqual(r["threshold"]["minima"][0], 174)
            self.assertEqual(
                r["rows"][2]["adaptive_pair"]["minima"], [None, None, 693, None, 203]
            )
            self.assertEqual(
                r["rows"][2]["adaptive"]["minima"], [89, 605, 498, 108, 86]
            )
            for phase in ("adaptive", "fixed"):
                self.assertEqual(
                    r["uncertain"][phase]["same_menu"],
                    r["uncertain"][phase]["hidden"]["minima"],
                )
                scheme = r["rows"][2][phase]
                for i, (meta, plans) in enumerate(scheme["witness"]):
                    w, first, cells, (_ch, _name, _j, _v, vals) = meta
                    self.assertEqual(paths.old.cells(vals), tuple(cells))
                    self.assertEqual([paths.old.costs(f, w) + 1 for f in frames], first)
                    fees = []
                    for mask, (mode, (key, group, extra, u, sub), branches) in zip(
                        cells, plans, strict=True
                    ):
                        self.assertEqual(sum(sub), mask)
                        for s, (fee, route) in zip(sub, branches, strict=True):
                            test = []
                            for l, f in enumerate(frames):
                                if not s >> l & 1:
                                    continue
                                cost = first[l] + extra[l]
                                if i == 0:
                                    self.assertTrue(
                                        set(f["goals"]) >= set(route) and route
                                    )
                                else:
                                    self.assertEqual(route[0], u)
                                    if i in (1, 3):
                                        self.assertIn(route[-1], f["goals"])
                                    cost += (
                                        paths.old.costs(f, route)
                                        + 5 * f["rule"][route[-1]]
                                    )
                                    if i >= 3:
                                        cost -= min(f["terms"])
                                test.append(cost)
                            self.assertEqual(max(test), fee)
                            fees.append(fee)
                    self.assertEqual(max(fees), scheme["minima"][i])


if __name__ == "__main__":
    unittest.main()
