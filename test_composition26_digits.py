"""Independent checks for the eight XXVI digit-group certificates."""

import unittest
from itertools import combinations
from zlib import decompress

from composition.campaign26 import ARCHIVE
from composition.twentyfive import faces as old_faces
from composition.twentyfive import harmonics as old_h
from composition.twentyfive import wires
from composition.twentyfour import harmonics as quartic
from composition.twentysix import digits, faces, paths, union
from composition.twentysix.common import XXIV, get


def read(name):
    return get(name, ARCHIVE)


class Tests(unittest.TestCase):
    def test_faces(self):
        a, b = read("faces"), get("faces")
        self.assertEqual((a["checked"], a["even_pairs"]), (30641, 166))
        self.assertEqual(a["unavailable"][3:], [[], []])
        rows = [x for x in b["answers"] if x[1] < 166]
        for rec, bound in zip(a["results"], (17, 7, 30, 21, 15)):
            raw = decompress(bytes.fromhex(rec["records"]))
            self.assertEqual(len(raw), 6 * len(rows))
            self.assertEqual(max(raw[::6]), bound)
            self.assertTrue(
                all(
                    x <= y <= z <= w
                    for y, x, z, w in zip(raw[::6], raw[1::6], raw[2::6], raw[3::6])
                )
            )
            self.assertEqual([x["bound"] for x in rec["global_bound"]], [bound, bound])
            col = rec["column"]

            def norm(g):
                return [[x] for x in g] if col == 3 else g

            def price(prefix, endpoint, right):
                end = [(old_faces.swap(v) if right else v) % (1 << 26) for v in endpoint]
                changes = [x ^ y for x, y in zip(prefix, end, strict=True)]
                return [
                    sum(x.bit_count() for x in changes),
                    (changes[0] | changes[-1]).bit_count(),
                    sum((a & b).bit_count() for a, b in zip(changes, end)),
                ][rec["metric"]]

            choices = [
                norm(g[col])[j] for g, j in zip(b["types"], rec["global_bound"][0]["assignment"])
            ]
            for row in rows:
                i, j = row[:2]
                if not any(
                    price(choices[i], x, False) <= bound and price(choices[j], x, True) <= bound
                    for x in norm(row[col])
                ):
                    self.fail((i, j))
        self.assertEqual(a["joint"]["missing"], [[13, 161], [19, 27], [31, 104], [108, 161]])
        witness = a["simultaneous"]
        domains = [v[4] for v in b["types"][:166]]
        choice = [k[i] for k, i in zip(domains, witness["answer"]["assignment"])]
        worst = [0] * 5
        for row, k in zip(rows, decompress(bytes.fromhex(witness["targets"])), strict=True):
            i, j = row[:2]
            for d, label in enumerate((i, j)):
                x, y = choice[label], row[4][k]
                cost = faces.delta(x[:1], y[:1], d)[::2] + faces.delta(x, y, d)
                worst = list(map(max, zip(worst, cost)))
            if (i, j) == (108, 161):
                for left in domains[i]:
                    for right in domains[j]:
                        for target in row[4]:
                            l = faces.delta(left[:1], target[:1], False)
                            r = faces.delta(right[:1], target[:1], True)
                            self.assertEqual((max(l[0], r[0]), max(l[2], r[2])), (18, 8))
        self.assertEqual(worst, [18, 8, 30, 21, 15])
        self.assertIsNone(
            faces.choose([3, 3, 3], [(0, 1, [2, 1]), (1, 2, [2, 1]), (2, 0, [2, 1])])[0]
        )

    def test_maximum(self):
        a = read("digits")
        self.assertEqual(a["visits"], [592, 480])
        self.assertEqual(a["keys"][0], [18, 58, 60, 117, 187, 200])
        names = digits.names_()
        keys, bases = digits.words()
        for r, t in zip(a["rows"], digits.marks(), strict=True):
            raw = decompress(bytes.fromhex(r["codes"]))
            self.assertEqual(len(raw), 83 * 170 * 7)
            self.assertEqual(
                (len(r["maximum"][0]), r["maximum_count"], len(r["greedy"][0])), (32, 87, 27)
            )
            self.assertEqual(len(r["no_loss"]), 3)
            sizes = [
                sum(names[i][0] == z for i in r["second"])
                for z in {names[q][0] for q in r["second"]}
            ]
            self.assertEqual(sorted(sizes), [1] * 3 + [2] * 32 + [3] * 4 + [4])
            self.assertEqual(len(set(map(tuple, r["maxima"]))), 87)
            self.assertEqual(sorted(r["effective"]), [16] * 4 + [17] * 83)
            for path, e in zip(r["maxima"], r["effective"], strict=True):
                self.assertEqual(len(set(path)), 32)
                self.assertEqual(e, len(t[5]) - len(digits.chart(t, names, path)[0]))
            self.assertEqual(17, (32 + sum(s - 2 for s in sizes)) // 2)
            self.assertEqual(sum(v["strict"] for v in r["stats"]), 9071)
            self.assertLess(r["work"][1], 1000000)
            for i, j in [(0, 0), (3, 12), (138, 39), (169, 82)]:
                loops, h = digits.chart(t, names, [r["second"][j]])
                codes = digits.old.replay(loops, h, keys[i], bases)[1]
                pos = 7 * (170 * j + i)
                self.assertEqual(list(raw[pos : pos + 7]), codes)
            for seq in [r["maximum"][0], r["maximum"][0][::2]]:
                loops, h = digits.chart(t, names, seq)
                self.assertEqual(digits.old.replay(loops, h, keys[0], bases)[1], [3] + [4] * 6)

    def test_cubes(self):
        a = read("incidence")
        self.assertEqual(a["control"], [50, 71, 1130])
        for k, n, b in [("digits", 156, 106), ("incidence", 7302, 1963)]:
            group = a[k]
            self.assertEqual(len(group["records"]), n)
            self.assertEqual(group["counts"]["joint_ties"], 0)
            self.assertEqual(group["counts"]["common"], b)
            for key, addr, menus, gain, checks, routes, joint in group["records"]:
                self.assertEqual(len(set(addr)), 3)
                self.assertEqual(len(routes), 6)
                self.assertTrue(any(v for p, v in routes))
                for m in joint:
                    self.assertTrue(all(any(x & m == x for x in g) for g in menus))
                allsets = [0]
                for menu in menus:
                    allsets = {i | j for i in allsets for j in menu}
                cost = min(x.bit_count() for x in allsets)
                self.assertEqual([x for x in allsets if x.bit_count() == cost], joint[:1])

    def test_paths(self):
        a = read("paths")
        self.assertEqual(a["stats"]["routes"], 66810)
        self.assertEqual(a["stats"]["pairs"], 1696474)
        self.assertEqual([r["first"] for r in a["roots"]], [2, 3])
        self.assertEqual([r["first"] for r in a["mirrored"]], [3, 2])
        for side, r in enumerate(a["roots"]):
            self.assertEqual((r["eventual"], r["frames"][3]["minimum"]), (5, 1))
            for n in list(range(1, 36)) + [10**9]:
                layer = next(
                    m for m in r["frames"] if m["start"] <= n and (not m["stop"] or m["stop"] >= n)
                )
                self.assertEqual(layer["identified"], n >= 5 or r["first"] <= n < 4)
                for rec, choice in zip(get("paths")["records"], layer["goals"]):
                    costs = [n * c + d for c, d in zip(rec["rule"], rec["plans"][side]["distance"])]
                    self.assertEqual([i for i, x in enumerate(costs) if x == min(costs)], choice)
        self.assertEqual(paths.interval([1, 1, 2], [5, 4, 0]), [[1, 4, None], [2, 1, 4]])

    def test_exchange(self):
        a = read("exchange")
        self.assertEqual(a["total"], 103781)
        self.assertEqual(a["intertwiners"], 40)
        self.assertEqual(sum(len(x[2]) for x in a["later"]), 27)
        self.assertEqual([v for v in a["counts"] if v[1] and int(v[0]) != v[1]], [["3", 2, 1]])
        self.assertEqual(a["check"]["gap"], [40, 1, [[1, 1], 6, 5], [[1, 1, 1], 33, 36]])
        self.assertEqual(sum(x != y for w, x, y in a["check"]["words"]), 48)
        self.assertEqual(len(a["transfer"]["cycles"]), 66)
        self.assertEqual(a["transfer"]["panels"]["gap"]["closed"], 264)
        for t in a["transfer"]["panels"]["late1"]["results"]:
            self.assertEqual((len(t[0][0]), t[2], t[4]), (28, 30, 1760040))
        for t in a["transfer"]["panels"]["gap"]["results"]:
            self.assertEqual([t[2], t[4]], [4, 6])

    def test_pricing(self):
        a, b = read("rdic"), get("rdic")
        self.assertEqual(len(a["exact"]), 113)
        self.assertEqual(len(a["repairs"]), 132)
        self.assertEqual(sum(bool(g) for m, g in a["repairs"]), 96)
        self.assertEqual(a["policies"][0][0]["costs"][-1], [0, 47, 4904, 5])
        self.assertEqual([len(g["impossible"]) for g in a["policies"][1]], [22, 2, 180, 59, 180])
        self.assertEqual([len(g["rows"]) for g in a["policies"][0]], [261, 255, 261, 255, 1890])
        triples = list(combinations(range(47), 3))
        for key, panel in enumerate(a["policies"]):
            for j, data in enumerate(panel[:4]):
                answers = decompress(bytes.fromhex(b["results"][key]["allowed"][j]))
                for i, _, _, (cap, d, tree) in data["rows"]:
                    addresses = [t for k, t in enumerate(b["keys"]) if k not in triples[i]]
                    costs = []
                    for h in range(44):
                        node = tree
                        cost = levels = 0
                        while isinstance(node, list):
                            x, yes, no = node
                            cost += (
                                1
                                + x.bit_count()
                                + 3
                                * len({base for q, (base, l) in enumerate(addresses) if x >> q & 1})
                            )
                            levels += 1
                            node = yes if x >> h & 1 else no
                        self.assertTrue((-node) & answers[44 * i + h])
                        costs.append((cost, levels))
                    self.assertEqual(list(map(max, zip(*costs))), [cap, d])

    def test_wire_averages(self):
        a, b = read("harmonics"), get("wires")
        w = a["wire"]
        self.assertEqual(a["old"], [521, 56, 14])
        self.assertEqual(len(w["groups"]), 538)
        self.assertEqual(sum(len(w["groups"][i]) for i, *_ in w["rows"]), 81769)
        for size, stats in w["spectra"]:
            self.assertTrue(all(v[1] == 1 and v[2][-1][0] == v[2][-1][1] for v in stats))
        projection = [(j & 15) + (16 if j & 48 else 0) for j in range(1, 64)]
        weights = [1 << (63 - sum(v & i == i for v in projection)) for i in range(32)]
        self.assertEqual([i for i, row in enumerate(w["rows"]) if not row[-1]], [2, 763, 787, 1697])
        for line, (kind, n, ties, witness, alias) in zip(
            b["search"]["hits"], w["rows"], strict=True
        ):
            cells = wires.cells([b["search"]["types"][j] for j in line[7:]], line[1:7])
            x, y, j = witness
            vals = [a - 2 * b for a, b in cells]

            def score(v):
                return sum(vals[k] for k in old_h.bits(v))

            self.assertEqual(score(x), score(y))
            self.assertEqual((x >> j & 1, y >> j & 1), (0, 1))
            self.assertEqual(score(x) + vals[j], score(x | 1 << j))
            self.assertNotEqual(score(x | 1 << j), score(y))

            def pair(z):
                return score(z), sum(vals[k] * weights[k] for k in old_h.bits(z))

            if alias:
                r, s, k = alias
                self.assertEqual(pair(r), pair(s))
                self.assertNotEqual(pair(r | 1 << k), pair(s | 1 << k))
            else:
                self.assertEqual(len({pair(t) for t, _ in old_h.wires.ideals(5)}), 7580)
        d = a["digits"]
        self.assertEqual((d["subsets"], d["difference"]), (4595, [0, 0, 0, 181]))
        for data in (d, d["other"]):
            self.assertEqual(len(data["records"]), 170)
            for rec, prof in zip(data["records"], data["profiles"]):
                self.assertEqual([r[0] for r in rec], [4] * 63 + [3])
                self.assertEqual([prof[k][0][1] for k in (0, 2, 3)], [1, 1, 1])
                self.assertTrue(all(len(v) == 3 and max(r[1] for r in v) <= 1 for v in prof))

    def test_union(self):
        a = read("union")
        self.assertEqual(a["old"], [134396, 154053])
        old = get("union")["rows"]
        for p, q in zip(old, a["rows"]):
            self.assertEqual(q["lower"], p["lower"] + len(q["claims"]))
            self.assertLessEqual(q["lower"], q["upper"])
            self.assertLessEqual(q["upper"], p["upper"])
            self.assertEqual(p["upper"] - q["upper"], sum(v[3] for v in q["method"][1]))
            resource = set()
            for x, y, m, c, h in q["claims"]:
                self.assertEqual(x & m, m)
                self.assertGreater(h, c)
                self.assertFalse({y, m} & resource)
                resource.update((y, m))
        q = a["rows"][2]
        self.assertEqual((q["lower"], q["upper"]), (17216, 17216))
        prev = get("harmonics", XXIV)
        f = prev["menus"][2]
        idx = quartic.slots(f, 0)
        rules = [[0, 0] for _ in range(1 << 14)]
        for source, (w, blob) in enumerate(prev["ranks"]):
            raw = decompress(bytes.fromhex(blob))
            for depth in (2, 3):
                table = quartic.tables(w, raw, depth)[0]
                for m, r in enumerate(rules):
                    x, y = map(lambda i: abs(table[idx[m | 1 << i]]), (12, 13))
                    if x != y:
                        r[x > y] |= 1 << (source * 2 + depth - 2)
        top, groups = union.partition(old[2])
        self.assertEqual(union.verify(top, groups | dict(q["changes"]), q["extra"], rules), 17216)
        # One transition emerging from a coarsened group must go to a
        # strict subfamily of the destination mask class.
        self.assertTrue(all(len(s) < top.count(r) for r, g, s in q["extra"]))
        # Reconstruct the lower witnesses independently on actual readings.
        full = (1 << 14) - 1
        data = union.decode(old[2]["clique"])
        weight = dict(zip(data[::2], data[1::2]))

        def conflict(x, y):
            s = full ^ (x & y)
            t = 0
            while True:
                a, b = rules[x | t]
                c, d = rules[y | t]
                if a & d or b & c:
                    return True
                if t == s:
                    return False
                t = (t - s) & s

        def adjacent(x, y):
            rows = [0] * 12
            for t in old_h.sub(full ^ (x & y)):
                a, b = rules[x | t]
                c, d = rules[y | t]
                for i in range(12):
                    v = (a >> (2 * i)) & 3
                    w = (b >> (2 * i)) & 3
                    if v | w:
                        for j in range(12):
                            if (v & (d >> (2 * j))) or (w & (c >> (2 * j))):
                                rows[i] |= 1 << j
            return rows

        def coloring(adj, n):
            order = sorted(range(len(adj)), key=lambda i: -adj[i].bit_count())

            def extend(parts, k):
                if k == len(order):
                    return True
                i = order[k]
                for j, p in enumerate(parts):
                    if not (adj[i] & p):
                        v = parts.copy()
                        v[j] |= 1 << i
                        if extend(v, k + 1):
                            return True
                if len(parts) < n and extend(parts + [1 << i], k + 1):
                    return True
                return False

            return extend([], 0)

        def extras(y, k, f):
            edges = [0] * 12
            for i in range(12):
                for j in range(i):
                    off = f[i] | f[j]
                    adj = [p | ((off >> b & 1) << 12) for b, p in enumerate(y)] + [off]
                    if not coloring(adj, k):
                        edges[i] |= 1 << j
                        edges[j] |= 1 << i
            return edges

        seen = []
        for x, y, m, c, h in q["claims"]:
            self.assertEqual([j for j in weight if not conflict(x, j)], [y])
            self.assertTrue(all(conflict(x, t) for t in seen))
            seen.append(x)
            ex = extras(adjacent(y, y), weight[y], adjacent(x, y))
            graph = [u | v for u, v in zip(adjacent(m, m), ex)]
            self.assertEqual(weight[m], c)
            self.assertFalse(coloring(graph, c))


if __name__ == "__main__":
    unittest.main()
