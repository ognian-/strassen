"""Independent finite checks for the XXVIII arithmetic panels."""

import unittest
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path

from composition.twentyeight import interior, phase, recovery, walsh
from composition.twentyeight.common import get


def now(name):
    return get(name, Path(__file__).parent / "artifacts" / "campaign28")


def face_counts(cost, margin):
    # Condition on the set of triangles and choose any additional
    # edges via their small cost generating function.
    vertices = [1 << i for i in range(9)]
    edges = [sum(q) for q in combinations(vertices, 2)]
    triangles = [sum(q) for q in combinations(vertices, 3)]
    p = min(cost[j] for j in edges)
    t = min(cost[j] for j in triangles)
    # Three distinct triangles use at least six edges. Four are
    # impossible, ruling out all larger faces as well.
    assert 6 * p + 4 * t >= margin and 8 * p >= margin
    answer = Counter()
    for size in range(4):
        if size and 3 * p + size * t >= margin:
            break
        for tri in combinations(triangles, size):
            forced = {i ^ b for i in tri for b in vertices if i & b}
            budget = margin - sum(cost[i] for i in tri) - sum(cost[i] for i in forced)
            if budget <= 0:
                continue
            groups = Counter(cost[j] for j in edges if j not in forced)
            options = {(0, 0): 1}
            for w, m in groups.items():
                update = Counter()
                for (n, v), count in options.items():
                    for j in range(min(m, (budget - 1 - v) // w) + 1):
                        update[n + j, v + j * w] += count * comb(m, j)
                options = update
            for (n, v), count in options.items():
                answer[10 + n + len(forced) + size] += count
    return answer


class Arithmetic(unittest.TestCase):
    def test_faces(self):
        w = now("wires")
        self.assertEqual(w["prior"], [185, 7558])
        self.assertEqual([r[0] for r in w["search"]["hits"]], [19] * 6)
        total = Counter()
        for row, detail in zip(
            w["replay"]["rows"], w["replay"]["detailed"], strict=True
        ):
            cells = detail["cells"]
            self.assertEqual(len(cells), 512)
            cost = [2 * b - a for a, b in cells]
            margin = -sum(c for j, c in enumerate(cost) if j.bit_count() <= 1)
            self.assertTrue(all(c > 0 for j, c in enumerate(cost) if j.bit_count() > 1))
            self.assertEqual(margin, row[0])
            actual = face_counts(cost, margin)
            self.assertEqual(
                list(map(list, sorted(actual.items()))),
                [[j, x] for j, x in enumerate(row[2], 10)],
            )
            total.update(actual)
        self.assertEqual(sum(total.values()), 2826217)
        self.assertEqual(w["counts"], list(map(list, sorted(total.items()))))
        m = w["mixed"]
        self.assertEqual((len(m["rows"]), m["failures"]), (167672, []))
        self.assertTrue(all(r[9] + r[10] > 0 for r in m["rows"]))

    def test_transcripts(self):
        z = now("recovery")
        for panel in z["panels"]:
            late = panel["late"]
            edges = [e for e in [5, 9, 6, 10, 18, 24] if not late or e == 18]
            for case in panel["cases"]:
                mask = case["mask"]
                direct = 0
                troublesome = [
                    e
                    for e in edges
                    if mask & e == e and recovery.bill(e, late)[0][0] > case["target"]
                ]
                if troublesome:
                    direct = 5 if all(e in troublesome for e in [10, 18, 24]) else 3
                self.assertEqual(case["opt"], [direct, direct])
                for budget, (a, k, fx) in enumerate(case["fees"]):
                    self.assertEqual(a, fx[0])
                    reached = set()
                    stack = [(k, [(i, 0) for i in range(6) if mask >> i & 1])]
                    while stack:
                        j, alive = stack.pop()
                        if j in reached:
                            continue
                        reached.add(j)
                        if j < 0:
                            self.assertFalse(alive)
                            continue
                        c, s, b, price, choices = panel["rows"][j]
                        self.assertEqual(c, sum(1 << i for i, d in alive if d == 0))
                        self.assertEqual(s, sum(1 << i for i, d in alive if d))
                        self.assertLessEqual(price, a)
                        for q, *ids in choices:
                            if not q:
                                self.assertEqual(
                                    price, recovery.bill(c | s, late)[0][0]
                                )
                            for answer, child in enumerate(ids):
                                new = [
                                    (i, d + int(q >> i & 1 != answer)) for i, d in alive
                                ]
                                stack.append(
                                    (child, [(i, t) for i, t in new if t <= 1])
                                )
        self.assertEqual([r["depth"] for r in z["universal"]], [5, 3])

    def test_fox(self):
        q = now("fox")
        self.assertEqual(Counter(r[4] for r in q["cross"]), {441: 447, 439: 12})
        self.assertEqual(len(q["repairs"]), 80)
        hits = []
        for r in q["special"]:
            delta = [sum(a * b for a, b in zip(w, r["form"])) for w in q["rows"]]
            self.assertEqual([j for j, z in enumerate(delta) if z], r["omitted"])
            for p in r["real"]:
                if "positive" not in p:
                    continue
                hits.append(r["omitted"])
                d = r["d"]

                def evalat(u, v, x):
                    def lin(m):
                        return [sum(a * b for a, b in zip(x, h)) for h in zip(*m)]

                    a, b = lin(u)
                    c, e = lin(v)
                    return a * c + d * b * e, b * c + a * e

                u, v, w, z = p["positive"]
                for i, j in combinations(range(6), 2):
                    x = [int(k == i) + 2 * int(k == j) for k in range(6)]
                    left = evalat(u, v, x)
                    right = evalat(w, z, x)
                    value = sum(
                        m * t * t
                        for m, t in zip(
                            (r["form"][j] for j in [0, 6, 11, 15, 18, 20]), x
                        )
                    )
                    self.assertEqual(left[1], right[1])
                    self.assertEqual(left[0] - right[0], value * r["denominator"] ** 2)
        self.assertEqual(hits, [[0, 1], [8, 9], [8, 9]])

    def test_clocks(self):
        q = now("clocks")
        self.assertEqual(len(q["ternary"]), 21)
        for t, d, r in q["ternary"]:
            self.assertGreater(d[0] * d[1], 0)
            self.assertGreater(r[0], 0)
        self.assertEqual(q["face"], [2, 3])
        self.assertEqual(q["summary"]["five"], [0, 2205, 1575, 630])
        self.assertEqual({len(r) for i, r in q["lost_mixed"]}, {3})

        self.assertEqual(len(q["double"]), 15)
        for _, (rank, _, _), triples, marks in q["double"]:
            self.assertEqual((rank, len(marks)), (9, 8))
            self.assertTrue(all(a * b > 0 for a, b in triples))

    def test_binary_gains(self):
        from composition.twentyeight import clocks
        from composition.twentyeight.common import XXV

        q = now("clocks")["binary"]
        direct = clocks.binary_evidence(get("clocks", XXV)["observations"])
        self.assertEqual(len(direct["minors"]), 70)
        self.assertEqual(len(q["minors"]), 70)
        self.assertEqual(sum(sum(row[-2:]) for row in q["designs"]), 35910)
        self.assertEqual(len(q["designs"]), 210)
        for e in range(9):
            c = Counter(clocks.binary_bank(range(5), e, 0))
            minimum = sorted(min(c[i, 0], c[i, 1]) for i in range(5))
            self.assertEqual(
                [sum(minimum[:2]), min(c[i, 0] + c[i, 1] for i in range(5))],
                [2 * e + 1] * 2,
            )
            self.assertEqual(sum(c.values()), 10 * e + 9)
            # Independent minimization conditional on the smallest
            # row multiplicity in any channel.
            low = min(
                max(2 * m, 2 * e + 1) + 4 * max(2 * m, 2 * (2 * e + 1 - m))
                for m in range(2 * e + 2)
            )
            self.assertEqual(sum(c.values()), low)

    def test_orders(self):
        a = now("phase")
        c, g, w = phase.source()
        z = a["outcomes"]
        self.assertEqual(sum(r["visits"] for r in a["orders"]), 11894)
        self.assertEqual(
            len(
                set(
                    (tuple(x["segment"]), x["signs"], x["first"], x["stage"])
                    for x in a["orders"]
                )
            ),
            1890,
        )
        self.assertEqual(
            [x["signals"][0]["joint"][1] for x in z], [57321, 57321, 22356]
        )
        for (lo, hi), row in zip(phase.p.SEGMENTS, z):
            for i, mask in enumerate([15, 1, 2, 3, 4, 5, 6, 7, 8, 12, 14]):
                idx = row["choices"][2][mask - 1][0][0]
                r = a["orders"][idx]
                subset = [case for j, case in enumerate(g) if mask >> (j % 4) & 1]
                order = r["path"] + sorted(set(range(14)) - set(r["path"]))
                forms = phase.p.alternatives(subset, order, w)
                # Independent replay at all tabulated points.
                points = [
                    phase.p.reduce(q, t) for q in forms for t in range(lo, hi + 1)
                ]
                self.assertEqual(
                    phase.old.maximum(points, c)["polynomial"], tuple(r["price"])
                )
        vals = [tuple(t["joint"]) for t in z[1]["signals"][:8]]
        self.assertEqual(phase.old.maximum(vals, c, -1)["ties"], [7])
        self.assertEqual(vals[7], (0, 53812, 0, 0))
        self.assertEqual(
            z[1]["signals"][8]["menus"]["magnus"]["any"][3], [0, 47040, 0, 0]
        )
        self.assertEqual(
            z[2]["signals"][7]["menus"]["magnus"]["any"][3], [6, -2303, 50770, 252386]
        )
        self.assertEqual(
            [[w[0] for w in [q[1] for q in g if q[0] == s][:4]] for s in (0, 1)],
            [[9, 3, 3, 1]] * 2,
        )

    def test_reciprocal_probes(self):
        z = now("phase")["observed"]
        costs, common = supplements(z["rows"])
        self.assertEqual(costs, {9: 108})
        self.assertEqual((len(common), min(common)), (220, 39))
        u = get("phase")["probe"]["records"]

        def fee9(i):
            return -sum(
                comb(13 - p - (i >> (p + 1)).bit_count(), 7)
                for p in range(8)
                if i >> p & 1
            )

        self.assertEqual([sum(map(fee9, q)) for q in u], [-5730, -6151])
        self.assertEqual(
            [sum(fee9(i) for i in q if not i & 1) for q in u], [-1048, -1084]
        )
        reader = next(r for r in z["rows"]["0/1"] if r[0] == 804)
        self.assertEqual(reader[3][:2], [[39, 42], [26, 26]])

    def test_stream(self):
        a = now("phase")["stream"]
        m = interior.critical()
        self.assertEqual(tuple(a["interior"]["price"]), m["price"])
        self.assertEqual(m["time"], [1045253771798988, 1045253771798989])
        fixed = a["fixed"]
        self.assertTrue(all(q["minimum"] == q["peak"] for q in fixed["graphs"]))
        self.assertEqual([q["exact"] for q in fixed["results"][:2]], ["interior"] * 2)
        # Reconstruct both winning scalar forms exactly. Each is
        # attained, and it dominates every alternative at the three
        # vertices of the real moment triangle.
        pool = [r["columns"] for r in fixed["graphs"] if r["minimum"] == 20]
        bank = [q for u in pool for q in (u, [u[j ^ 8] for j in range(16)])]
        for j in (2, 3):
            forms = set()
            for u, v in get("phase")["phase"]["pooled"]["pairs"]:
                for s, t in [(1, 1), (1, -1), (-1, 1), (-1, -1)]:
                    w = phase.old.prev.weight(u, v, s, t)
                    for other in bank:
                        row = [x * (a - b) for x, a, b in zip(w, bank[j], other)]
                        forms.add(
                            tuple(
                                sum(
                                    x
                                    for i, x in enumerate(row)
                                    if min(i.bit_count(), 2) == d
                                )
                                for d in range(3)
                            )
                        )
            self.assertIn((27, 7, -9), forms)
            self.assertTrue(
                all(x <= 27 and x + y <= 34 and x + y + z <= 25 for x, y, z in forms)
            )
        q = a["priority"]
        self.assertEqual(
            sum(sum(r["counts"]) + 30 - r["peak"] for r in q["graphs"]) * 2, 2080496
        )
        self.assertEqual(
            [r["exact"][0] for r in q["results"] if r["segment"] == 1],
            [18] * 3 + [22] + [30] * 5 + [26] * 4 + [18] * 4,
        )
        # One independent interval graph. At cap k every subset of
        # k-14 retained intervals fits, and all 16 overlap at peak.
        g = q["graphs"][0]
        self.assertEqual(g["counts"], [comb(16, j) for j in range(17)])
        for v in q["results"]:
            for name, count, mask, columns in v["winners"]:
                g = q["graphs"][name // 2]
                work = g["columns"][:]
                for i, (k, start, end) in enumerate(g["intervals"]):
                    if not mask >> i & 1:
                        work[k - 1] += 1
                self.assertEqual(
                    columns, [work[j ^ (8 * (name % 2))] for j in range(16)]
                )

    def test_labelled_insertion(self):
        w = now("wires")
        changes = Counter()
        for edge in [j for j in range(512) if j.bit_count() == 2]:
            a, v = insertion_menu(w, 4, [edge])
            b, d = insertion_menu(w, 5, [edge])
            changes[a == b, v == d, bool(v & d)] += 1
        self.assertEqual(
            changes,
            {(False, False, False): 21, (True, True, True): 8, (True, False, True): 7},
        )
        for i in [4, 5]:
            self.assertEqual(insertion_menu(w, i, [129]), (3, {385}))
        self.assertEqual(insertion_menu(w, 4, [129, 384]), (2, {385}))
        price, ties = insertion_menu(w, 5, [129, 384])
        self.assertEqual((price, len(ties), 385 in ties), (1, 13, False))

    def test_deadlines(self):
        a = now("phase")["stream"]["priority"]
        q = a["graphs"][5]
        self.assertEqual(q["name"], "attain")
        self.assertEqual(q["counts"][7], 11440)

        # Exact same order, arithmetic work and reread count.
        def price(mask):
            self.assertEqual(mask.bit_count(), 7)
            fees = phase.old.prev.weight(14, 4, 1, -1)
            return sum(
                fees[j - 1]
                for i, (j, _, _) in enumerate(q["intervals"])
                if not mask >> i & 1
            )

        self.assertEqual(price(127) - price(23077), 32)
        row = next(r for r in a["results"] if r["segment"] == 1 and r["cap"] == 21)
        self.assertEqual(row["winners"][0][:3], [10, 1520, 823])
        self.assertEqual(row["exact"], [30, 0, 0])

    def test_walsh(self):
        from composition.twentyeight.stream import bank0

        data = now("walsh")
        self.assertEqual(data["sets"][:4], [348332, 11502151105, 716155314, 41404225])
        self.assertEqual([q[-1] for q in data["signed"]], [0] * 4)
        self.assertEqual([r["core"] for r in data["examples"]], [62, 62, 63, 63])
        self.assertEqual(len(bank0()["attain"]["ops"]), 72)
        for t, (r, s) in enumerate(
            zip(data["examples"], data["crossings"], strict=True)
        ):
            self.assertEqual(r["parameters"][0], t)
            self.assertEqual(s["price"], 21)
            self.assertEqual(phase.last.schedule("test", r, False)["price"], 21)
            a, b, u, v, h, z = r["mixed"]
            self.assertEqual(r["trace"]["last"], h)
            self.assertTrue(
                all(u not in [abs(i), abs(j)] for i, j, _ in r["ops"][h - 16 :])
            )
            self.assertEqual(list(walsh.examples())[t]["columns"], r["columns"])
            for i in range(16):
                value = [0] + [2 * int(k == i) for k in range(16)]

                def read(j):
                    return value[abs(j)] * (-1 if j < 0 else 1)

                for j, k, d in r["ops"]:
                    out = read(j) + read(k)
                    if d < 0:
                        self.assertFalse(out % 2)
                    value.append(out * 2 if d > 0 else out // 2 if d < 0 else out)
                self.assertEqual(sum(bool(x) for x in value[17:]), r["columns"][0][i])
                self.assertEqual(
                    [read(j) for j in r["outputs"]],
                    [2 * (-1) ** (i & k).bit_count() for k in range(16)],
                )
                self.assertEqual(value[u], value[a] + value[b])
            live = set(map(abs, r["outputs"]))
            for j, n in zip(reversed(s["order"]), reversed(s["widths"]), strict=True):
                self.assertEqual(len(live), n)
                live.remove(j)
                live.update(abs(h) for h in r["ops"][j - 17][:2] if h)
            self.assertEqual(live, set(range(1, 17)))


def supplements(a):
    # Marked degree-four secondary readings that restore all 12
    # identities while retaining both physical separations.
    first = get("fibres")["rows"]
    second = now("chiral")["rows"]

    def key(vals):
        return sum(
            1 << p
            for p, (i, j) in enumerate(combinations(range(12), 2))
            if vals[i] == vals[j]
        )

    bank = []
    for (_, fee, _, v), entry in zip(a["magnus"], second, strict=True):
        bank.append(
            (fee, key(entry[2]), sum(1 << j for j in (0, 1) if len(set(v[j])) == 1))
        )
    out = Counter()
    common = set(range(len(bank)))
    for i, _, labels, v in a["1/8"]:
        if "decision" not in labels:
            continue
        missed = key(first[i][-1])
        fail = sum(1 << j for j in (0, 1) if len(set(v[j])) == 1)
        low = min((w for w, q, t in bank if not q & missed and not t & fail), default=0)
        out[low] += 1
        common.intersection_update(
            i
            for i, (w, q, t) in enumerate(bank)
            if w == low and not q & missed and not t & fail
        )
    return out, sorted(common)


def insertion_menu(w, idx, edges):
    cells = w["replay"]["detailed"][idx]["cells"]
    margin = w["replay"]["rows"][idx][0]
    cost = [2 * y - x for x, y in cells]
    m = margin - sum(cost[j] for j in edges)
    assert m > 0
    best = 999
    ties = set()
    for j in range(512):
        if j.bit_count() < 2 or j in edges:
            continue
        if (1 << j.bit_count()) - 1 - j.bit_count() - len(edges) > best:
            continue
        add = []
        k = j
        while k:
            if k.bit_count() >= 2 and k not in edges:
                add.append(k)
            k = (k - 1) & j
        if len(add) > best or sum(cost[v] for v in add) < m:
            continue
        if len(add) < best:
            best = len(add)
            ties = set()
        ties.add(j)
    return best, ties
