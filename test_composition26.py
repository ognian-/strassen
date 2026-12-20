"""Cross-checks on the Campaign XXVI global panels."""

import unittest
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from math import gcd

from composition.campaign26 import ARCHIVE, PANELS
from composition.twentysix.common import get as prior, XXIV, XXIII
from composition.twentysix import knots, comparisons
from composition import knot_pilot as braid
from composition import planar_pilot as planar
from composition.twentyfive.rotations import keys, loads
from composition.twentyfour.paired import inverse, rank3
from composition.twentyfive.compiler import blocks, partial, compile_pair, verify, live
from composition.twentythree.execution import evaluate
from composition.twentysix.exchange import physical, ALPHABET
from composition.twentyfour.dispatch import groups


@cache
def get(name):
    return prior(name, ARCHIVE)


class Crossing(unittest.TestCase):
    def test_wrong_reading(self):
        from composition.twentysix.reliable import correct

        p = get("reliable")
        base = get("knots")["panel"]
        probes = list(map(braid.matrix, base["probes"] + p["suffixes"]))
        self.assertEqual(len(set(probes)), 248)
        self.assertEqual(
            set(probes[52:]),
            {
                m
                for s in product("abAB", repeat=6)
                if (m := braid.matrix(s)) not in probes[:52] and (m[0] + m[3]) % 2
            },
        )
        bad = set()
        for ids, a, b, obs in p["cheap"] + p["initial"] + p["extension"]["collisions"]:

            def lift(w):
                return braid.matrix(
                    "".join(
                        {"x": "aa", "y": "bb", "X": "AA", "Y": "BB", "z": braid.Z}[s]
                        for s in w
                    )
                )

            self.assertNotEqual(lift(a), lift(b))
            for h in (a, b):
                self.assertEqual(
                    list(braid.observe(lift(h), [probes[i] for i in ids])), obs
                )
            bad.add(tuple(ids))
        for triple in combinations(range(52), 3):
            if triple[1] < 8:
                self.assertIn(triple, bad)
        for t in base["optimal"]:
            for i in range(52, 248):
                self.assertTrue(any((*q, i) in bad for q in combinations(t, 2)))
        four = set(map(tuple, p["through_four"]))
        self.assertEqual(len(four), 164)
        for t in four:
            for i in range(t[-1] + 1, 52):
                self.assertFalse(all((*r, i) in four for r in combinations(t, 3)))
        winner = list(map(braid.matrix, p["winner"]))
        self.assertEqual(sorted(map(len, p["winner"])), [4, 4, 4, 4, 6])
        m = braid.matrix("aaBBbbAAaabb" * 13 + braid.Z)
        for i in range(5):
            vals = list(braid.observe(m, winner))
            vals[i] = 10**80 + 1
            self.assertEqual(correct(vals, winner), m)
        self.assertEqual(p["tested"], 6440)

    def test_classification(self):
        panel = get("knots")["panel"]
        probes = list(map(braid.matrix, panel["probes"]))

        def pure(word):
            return braid.matrix(
                "".join(
                    {"x": "aa", "y": "bb", "X": "AA", "Y": "BB", "z": braid.Z}[s]
                    for s in word
                )
            )

        bad = set()
        for ids, a, b, obs in panel["extension"]["collisions"]:
            self.assertNotEqual(pure(a), pure(b))
            for h in (a, b):
                self.assertEqual(
                    list(braid.observe(pure(h), [probes[i] for i in ids])), obs
                )
            bad.add(tuple(ids))
        self.assertEqual(len(bad), 950)
        # Reconstruct the initial collision set on triples by column slices.
        vals = list(zip(*(braid.observe(m, probes) for _, m in braid.histories(4))))
        cert = set()
        for i, j, k in combinations(range(len(probes)), 3):
            if len(set(zip(vals[i], vals[j], vals[k]))) < len(vals[i]):
                bad.add((i, j, k))
            elif knots.proof([probes[i], probes[j], probes[k]]):
                cert.add((i, j, k))
        remaining = []
        for q in combinations(range(len(probes)), 4):
            t = set(combinations(q, 3))
            if t & bad:
                continue
            self.assertTrue(t <= cert)
            remaining.append(list(q))
        self.assertEqual(len(remaining), 164)
        self.assertEqual(remaining, get("reliable")["through_four"])
        self.assertEqual(
            [q for q in remaining if sum(len(panel["probes"][i]) for i in q) == 14],
            panel["optimal"],
        )
        self.assertEqual(len(panel["optimal"]), 16)

    def test_lower(self):
        w = get("knots")["panel"]
        # Enumerate literal words, ignoring the BFS order used by the search.
        all_words = {}
        for d in (2, 4):
            for word in product("abAB", repeat=d):
                m = braid.matrix(word)
                if (m[0] + m[3]) % 2:
                    all_words.setdefault(m, d)
        probes = list(map(braid.matrix, w["probes"]))
        self.assertEqual({m: len(s) for s, m in zip(w["probes"], probes)}, all_words)
        hist = dict(braid.histories(4))
        bad = set()
        for ids, a, b, sign in w["collisions"]:
            self.assertNotEqual(hist[a], hist[b])
            for s in (a, b):
                self.assertEqual(
                    list(braid.observe(hist[s], [probes[i] for i in ids])), sign
                )
            bad.add(tuple(ids))
        cheap = 0
        for t in combinations(range(len(probes)), 4):
            if sum(all_words[probes[i]] for i in t) < 14:
                cheap += 1
                self.assertTrue(any(g in bad for g in combinations(t, 3)))
        self.assertEqual(cheap, 29022)

    def test_inverse(self):
        panel = get("knots")["panel"]
        self.assertEqual(sorted(map(len, panel["winner"])), [2, 4, 4, 4])
        for words, info, n in panel["triples"]:
            self.assertEqual(n, 8746)
            a, b, c, d = info["kernel"]
            self.assertTrue((a + d) % 2)
            self.assertEqual(gcd(a, b, c, d), 1)
            t = list(map(braid.matrix, words))
            for u, v, w, y in t:
                self.assertEqual(a * u + b * w + c * v + d * y, 0)
            self.assertTrue(any(x % info["divisor"] for x in info["augmented"]))
            for word in ("aabbAA", "bb" * 110 + "AA" * 68, braid.Z + "aabb" * 20):
                m = braid.matrix(word)
                self.assertEqual(knots.decode(braid.observe(m, t), t), m)

    def test_local(self):
        z = get("knots")
        bits = [0] + planar.binary_rows(planar.centered(planar.loop_rows(6)))
        support = z["graph"]["kernel"]["support"]
        for name, edges in planar.edges(6).items():
            v = z["spans"][name]
            self.assertTrue(all(tuple(e) in edges for e in v["forest"]))
            d = len(v["forest"])
            self.assertEqual(
                planar.rank2((1 << x) ^ (1 << y) for x, y in v["forest"]), d
            )
            self.assertEqual(
                v["rank"], planar.rank2(bits[x] ^ bits[y] for x, y in edges)
            )
            for i, (x, y) in enumerate(v["forest"]):
                signal = (bits[x] ^ bits[y]) | (1 << (131 + i))
                val = sum(
                    ((signal >> h) & 1) << j for j, h in enumerate(v["measurements"])
                )
                word = sum(
                    ((val & row).bit_count() % 2) << j
                    for j, row in enumerate(v["inverse"])
                )
                self.assertEqual(word, 1 << i)
            t = v["travel"]
            if "cost" in t:
                self.assertEqual([r[0] for r in t["paths"]], support[:10])
                self.assertEqual(sorted(r[-1] for r in t["paths"]), support[10:])
                self.assertEqual(sum(len(p) - 1 for p in t["paths"]), t["cost"])
                for p in t["paths"]:
                    self.assertTrue(
                        all(tuple(sorted(pair)) in edges for pair in zip(p, p[1:]))
                    )
            else:
                self.assertTrue(any(len(c) % 2 for c in v["components"]))
        self.assertEqual([t["trace"] for t in z["projectors"]], [4, 6])


class Prices(unittest.TestCase):
    def test_pairs(self):
        # Directly forbid opposite values on two coordinates, equal
        # evaluations in just one column, and two balanced columns.
        total = 0
        for a in combinations(range(1, 8), 3):
            for b in permutations(range(1, 8), 3):
                signals = []
                for i in range(1, 8):
                    for j in range(2):
                        v = []
                        for x, y in zip((0, *a), (0, *b)):
                            u = (-1) ** ((i & x).bit_count())
                            t = (-1) ** ((i & y).bit_count() + j)
                            v.append((u + t, u - t))
                        signals.append(v)

                def possible(x, y):
                    if not any(map(sum, zip(*x))) and not any(map(sum, zip(*y))):
                        return False
                    for i, j in combinations(range(4), 2):
                        if (x[i] == x[j]) != (y[i] == y[j]):
                            return False
                        if all(a == -b for a, b in zip(x[i] + y[i], x[j] + y[j])):
                            return False
                    return True

                @cache
                def match(rest):
                    if not rest:
                        return True
                    u, *v = rest
                    return any(
                        possible(signals[u], signals[w])
                        and match(tuple(q for q in v if q != w))
                        for w in v
                    )

                self.assertFalse(match(tuple(range(14))))
                total += 1
        self.assertEqual(total, sum(get("square")["isolated"].values()))
        self.assertEqual(get("square")["identities"], 13)

    def test_jones(self):
        p = get("representations")
        self.assertEqual(
            {v[0] for v in p["completions"]}, {i for i in range(768) if i & 255 != 255}
        )
        self.assertTrue(all(d < 0 for m, w, d in p["completions"]))
        self.assertEqual({u[0] for u in p["before"]}, {1})
        self.assertEqual({tuple(t[-1:]) for t in p["after"]}, {(5,)})
        self.assertEqual(
            [min(v[1] for v in pair) for pair in p["bounds"]], [68, 91, 151]
        )
        n, counts, bills = p["trials"][0]
        self.assertEqual(n, 128 + sum(counts))
        self.assertEqual(
            [bills[f"{m}/{j}"][-1] for m in (2, 3) for j in (0, 1)], [0, 43318, 0, 301]
        )
        self.assertEqual(get("coupled")["lower"], 199)
        v = get("variations")
        self.assertEqual(v["control"], [1592, 1592])
        self.assertEqual(v["prior"], v["exponents"])
        self.assertEqual([a["increment"] for a in v["ranks"]], [360, 360])
        self.assertTrue(
            all(all(a < b for a, b in zip(row, row[4:])) for row in v["powers"])
        )

    def test_packed(self):
        from random import Random

        data = Random(2611)
        idx = comparisons.Index()
        entries = {}
        for _ in range(90):
            key = data.randrange(1, 1 << 14)
            if entries and data.randrange(3) == 0:
                del entries[data.choice(sorted(entries))]
            else:
                entries[16 * key] = 2
            idx.update(entries)
            self.assertEqual(
                idx.live, comparisons.packed({x // 16 for x in entries})[0]
            )
        self.assertEqual(len(get("comparisons")["records"]), 64)
        self.assertEqual(
            sum(t[4][2] > 0 and t[2] > 0 for t in get("comparisons")["records"]), 16
        )

    def test_schedules(self):
        p = prior("compiler")
        lib = list(blocks())
        totals = Counter()
        upper = {t[0]: t[2] for t in get("compiler")["records"]}
        for pos, lo, hi, trials, seq in get("order"):
            self.assertEqual(lo, hi)
            self.assertTrue(all(s in (0, 1) for c, n, s in trials))
            m, i, j, k, h, a, n, r, l, *v = p["records"][pos]
            totals[n, r, lo] += 1
            if not seq:
                self.assertEqual(hi, upper[pos])
                continue
            x = partial(i, lib[i][1], (m ^ (lib[i][0] & lib[j][0])) | k)
            y = partial(j, lib[j][1], m ^ k)
            base, _ = compile_pair(x, y, m)
            self.assertEqual(sorted(seq), list(range(19, 19 + len(base["ops"]))))
            rename = {u: u for u in range(19)}
            ops = []
            for j in seq:
                op, z, t = base["ops"][j - 19]

                def f(v):
                    return (1 if v >= 0 else -1) * rename[abs(v)]

                ops.append([op, f(z), f(t)])
                rename[j] = len(ops) + 18
            new = dict(base, ops=ops, outputs=list(map(f, base["outputs"])), peak=hi)
            self.assertEqual(live(new), hi)
            verify(new)
        self.assertEqual(
            totals, {(17, 31, 17): 864, (17, 31, 18): 1440, (18, 28, 18): 288}
        )

    def test_policies(self):
        z = get("execution")
        for r in z["streams"]:
            self.assertTrue(26001 <= r["seed"] <= 26024)
        for k, s in z["policies"].items():
            if k.startswith("protected"):
                self.assertEqual(s[-1], 23)
            self.assertEqual(
                [evaluate(r, s) for r in z["streams"]],
                [t[:-4] for t in z["results"][k]],
            )
        w = get("primes")
        for a in w["results"]:
            self.assertEqual(a["keys"][a["policy"]], w["frozen"][str(a["degree"])])
            costs = [max(row) - v for x, row in a["trace"] for v in [row[a["policy"]]]]
            self.assertEqual(max(costs), a["worst"][a["policy"]])


class Controllers(unittest.TestCase):
    def test_exact_probes(self):
        z = get("probes")
        # Verify the dual without the cover solver. Every weighted obligation
        # must itself occur as the full set of maximizers of some pair.
        a = planar.loop_rows(6)
        joint = set()

        def verify(name, masks):
            res = z["sectors"][name]
            minimal = set(res["minimal"])
            self.assertTrue(minimal <= masks)
            for label, charges in (("unit", [1] * 132), ("priced", z["costs"])):
                r = res[label]
                chosen = sum(1 << j for j in r["panel"])
                self.assertTrue(all(m & chosen for m in masks))
                self.assertEqual(sum(charges[j] for j in r["panel"]), r["bill"])
                self.assertTrue(all(m in minimal and x > 0 for m, x in r["dual"]))
                self.assertEqual(sum(x for m, x in r["dual"]), r["bill"])
                for j, c in enumerate(charges):
                    self.assertLessEqual(sum(x for m, x in r["dual"] if m >> j & 1), c)

        for name, edges in planar.edges(6).items():
            slopes = [max(abs(v[i] - v[j]) for i, j in edges) for v in a]
            masks = set()
            for x, y in combinations(a, 2):
                val = [-(-abs(i - j) // b) for i, j, b in zip(x, y, slopes)]
                best = max(val)
                masks.add(sum(1 << j for j, w in enumerate(val) if w == best))
            verify(name, masks)
            joint.update(masks)
        verify("joint", joint)
        self.assertEqual(
            [
                z["sectors"][s]["priced"]["bill"]
                for s in ("shared", "rotation_only", "tl_only", "joint")
            ],
            [413, 577, 413, 684],
        )

    def test_rotation_diameter(self):
        for n in range(2, 10):
            for tree in planar.trees(n):
                a = planar.matching(planar.dyck(tree))
                b = tuple((a[i - 1] + 1) % (2 * n) for i in range(2 * n))
                self.assertEqual(planar.loops(a, b), 1)

    def test_hidden(self):
        opts = prior("dispatch", XXIV)["cells"]
        for label, a in get("fold")["hidden"].items():
            h = int(label)
            self.assertEqual(len(a["groups"]), {1: 273, 2: 482}[h])
            self.assertEqual(
                sorted(x for b in a["groups"] for x in b), list(range(512))
            )
            for i, b in enumerate(a["groups"]):
                for x in b:
                    for length in range(h + 1):
                        for seq in product(range(9), repeat=length):
                            j, y = i, x
                            for q in seq:
                                j, y = a["transitions"][j][q], y | 1 << q
                            self.assertIn(y, a["reached"][j])
                            self.assertTrue(
                                all(
                                    c and c & opt[y] == c
                                    for c, opt in zip(a["answers"][j], opts)
                                )
                            )
        self.assertEqual(get("fold")["pairs"]["3"], 103)
        for x, edits, early, (d, _), two, choices, fixed in get("dispatch")["rows"]:
            self.assertEqual(
                fixed,
                (len(groups([[r[i] for i in edits] for r in opts])) - 1).bit_length(),
            )
            self.assertEqual(two, fixed)
            self.assertLessEqual(early, d)
            self.assertLessEqual(d, two)
            for i, (l, _), (r, _) in choices:
                self.assertEqual(max(l, r) + 1, two)

    def test_addresses(self):
        opts = prior("dispatch", XXIV)["cells"]
        failed = prior("fold")["horizon"]["1"]["failed"]
        prices = get("search")["repairs"]["prices"]
        self.assertEqual(min(t["best"] for t in prices["error"].values()), 6)
        self.assertNotIn("1", prices["error"])
        for group in (failed[:5], failed[5:]):
            received = {}
            for block in group:
                for x in block:
                    for b in [0, 1, 2, 16, 32, 64]:
                        for edit in [0] + [1 << i for i in range(9)]:
                            for j, r in enumerate(opts):
                                key = ((x & 115) ^ b, edit, j)
                                received[key] = (
                                    received.get(key, r[x | edit]) & r[x | edit]
                                )
                                self.assertTrue(received[key])
        self.assertEqual(len(get("search")["repairs"]["obstructions"]), 33)

    def test_search_words(self):
        for tag, g in get("search")["exchange"].items():
            start, step, read = physical(tag)
            _, _, d, words, _ = g["results"][0]
            actual = []
            for n in range(d + 1):
                for seq in product(ALPHABET, repeat=n):
                    v = start
                    for a in seq:
                        v = step(v, a)
                    row = read(v)
                    if sum(row[:9]) != sum(row[9:]):
                        self.assertEqual(n, d)
                        actual.append(list(seq))
            self.assertEqual(sorted(actual), words)
        for i in (0, 1):
            t = [a for f in get("search")["rotations"][i::2] for a in f["results"]]
            self.assertEqual(len(t), 3152)
            self.assertTrue(
                all(row[4][0][0] >= row[4][1][0] >= row[4][2][0] for row in t)
            )

    def test_validation(self):
        for name, m in get("targets")["machines"].items():
            rows = list(map(dict, m["arcs"]))
            self.assertEqual(len(set(m["blocks"])), len(rows))
            self.assertEqual(len(rows), 136 if name == "action" else 1058)
            sig = [
                (t[1], tuple((a, m["states"][v][1]) for a, v in sorted(edge.items())))
                for t, edge in zip(m["states"], rows)
            ]
            self.assertEqual(len(set(sig)), len(rows))
        self.assertEqual(get("targets")["controls"][:2], [51, 150])


class Programs(unittest.TestCase):
    def test_tours(self):
        faces = get("rotations")
        self.assertEqual(sum(sum(r["extra"]) for r in faces), 21141472)
        self.assertEqual(sum(r["minimum"] for r in faces), 104040)
        for f in faces:
            k = f["k"]
            self.assertEqual(len(f["costs"]), 24)
            for label, (n, w, old, mm) in f["costs"].items():
                name, cyc, cap, fee = label.split("/")
                d = [keys(path)[int(name == "wire")] for path in f["witnesses"][w]]
                a, b = loads(d, k + (int(cap) or 1), int(cyc))
                self.assertEqual(
                    n, int(fee) * (a if int(cap) else b) + sum(map(len, d)) - 4 * k
                )
                self.assertLessEqual(n, old)
                if name == "wire":
                    self.assertEqual(n, 4 + (0 if int(cyc) else (k + 1) * int(fee)))
        b = get("boxes")
        self.assertEqual(b["total"], 17824528)
        self.assertEqual({s[3]["peak"] for _, v in b["walsh"] for s in v}, {1600})

    def test_paired(self):
        rows = get("paired")
        self.assertEqual(sum(t["frontier"][0][1] for t in rows), 188)
        self.assertEqual(sum(t["frontier"][-1][1] for t in rows), 154)
        src = prior("lifts", XXIII)
        for t in rows:
            k, i = t["id"]
            r = [v["best"] for v in src["cuts"][k] if v["best"]][i]
            P = r["projection"]
            n, w, _, z, det = t["frontier"][-1]
            self.assertTrue(w == sum(17 - j for j in t["ranks"]) or n + 1 >= w)
            self.assertEqual(w, sum(m.bit_count() for j, b, m, s in z))
            for h, b in enumerate(r["frames"]):
                mat = [[(x & y).bit_count() for y in b] for x in P]
                for j, q, m, s in z:
                    self.assertEqual(b[j] >> q & 1, m >> h & 1)
                    if m >> h & 1:
                        for a, x in zip(mat, P):
                            a[j] += 256 * s * (x >> q & 1)
                self.assertEqual(rank3(mat), 17)
                self.assertEqual(inverse(mat, 256 * 81)[0], det[h])

    def test_transport(self):
        data = get("transport")
        self.assertEqual(data["control"], 1675)
        self.assertEqual(sum(t[-1].get("impossible", False) for t in data["joint"]), 11)
        self.assertEqual(len(data["individual"]), 345)
        for t in data["joint"] + data["individual"]:
            ans = t[-1]
            self.assertNotIn("limit", ans)
            if "cost" in ans:
                self.assertEqual(sum(x.bit_count() for x in ans["pair"]), ans["cost"])
        for v in get("lifts")["recipes"]:
            self.assertTrue(all(t == [[0, 0, [], True]] for t in v["levels"]))


class Quotients(unittest.TestCase):
    def test_tiny_residuals(self):
        # Exhaust the 2 x 2 x 2 binary cube by adding actual products.
        import subprocess
        from tempfile import TemporaryDirectory
        from pathlib import Path
        from composition.twentysix.common import HERE
        from composition.nine.matrix import build

        def cube(terms):
            v = 0
            for x, y, z in terms:
                for i, j, k in product(range(2), repeat=3):
                    if x >> i & 1 and y >> j & 1 and z >> k & 1:
                        v ^= 1 << (4 * i + 2 * j + k)
            return v

        basis = {cube([a]) for a in product(range(1, 4), repeat=3)}
        ranks = {0: 0}
        for d in range(1, 4):
            for a in list(ranks):
                for b in basis:
                    ranks.setdefault(a ^ b, d)
        self.assertEqual(len(ranks), 256)
        with TemporaryDirectory() as folder:
            runner = Path(folder) / "tiny"
            subprocess.run(
                ["g++", "-std=c++17", "-I", HERE, "-o", runner, "-x", "c++", "-"],
                input=r"""
            #define XXVI_NO_SPLITS_MAIN
            #include "splits.cpp"
            int main(){
                for(int i=0;i<256;i++){
                    M a{i>>4&3,i>>6&3}, b{i&3,i>>2&3};
                    for(int k=0;k<=3;k++){
                        T z;
                        bool ok=complete(a,b,k,0,1,2,z);
                        cout<<i<<" "<<k<<" "<<ok;
                        for(auto t:z)for(int x:t)cout<<" "<<x;
                        cout<<"\n";
                    }
                }
            }
            """,
                text=True,
                check=True,
            )
            rows = subprocess.check_output([runner], text=True).splitlines()
            self.assertEqual(len(rows), 1024)
            for row in rows:
                m, k, ok, *v = map(int, row.split())
                self.assertEqual(ok, ranks[m] <= k)
                if ok:
                    self.assertLessEqual(len(v), 3 * k)
                    self.assertEqual(cube(zip(*[iter(v)] * 3)), m)
            # On mixed legs use an empty projected expression and the
            # six surviving unit products in the mixed projection kernel.
            host = [(x, y, z) for x, y, z in product((1, 2), repeat=3) if x * y != 4]
            data = " ".join(str(a) for term in host + [(0, 0, 0)] * 17 for a in term)
            data += "\n" + "".join(f"{m} 0 1 1 1 0\n" for m in range(64))
            raw = subprocess.check_output(
                [build(folder, "direct", HERE)], input=data, text=True
            )
            self.assertEqual(len(raw.splitlines()), 64)
            for row in raw.splitlines():
                m, c, *v = map(int, row.split())
                bits = cube([t for i, t in enumerate(host) if m >> i & 1])
                self.assertEqual(c, ranks[bits])
                self.assertEqual(bits, cube(zip(*[iter(v[11:])] * 3)))

    def test_lifts(self):
        from composition.twentytwo.steering import tensor, variants, encode

        hosts = {
            k: [list(map(int, l.split())) for l in encode(v).splitlines()]
            for k, v in variants()
        }
        sizes = Counter()
        for k, records in get("direct")["rows"].items():
            for m, best, visits, *v in records:
                self.assertEqual(sum(v[:10]), 2048)
                self.assertEqual(len(v), 10 + 3 * best)
                actual = tensor(zip(*[iter(v[10:])] * 3))
                self.assertEqual(
                    actual, tensor(t for i, t in enumerate(hosts[k]) if m >> i & 1)
                )
                sizes[best] += 1
        self.assertEqual(sizes, {15: 88, 16: 118})
        q = get("splits")
        self.assertFalse(q["hits"])
        self.assertEqual(sum(n for k, n in q["sizes"]), 3149)
        self.assertEqual(sum(len(v) for v in q["mixed"].values()), 968)
        self.assertTrue(all(r[1] > 14 for v in q["mixed"].values() for r in v))
        self.assertTrue(all(r[4] == 0 for v in q["same"].values() for r in v))

    def test_basis_retention(self):
        from composition.twentysix.retained import graphs

        bysize = Counter()
        for (k, m, vs, edges), row in zip(
            graphs(ARCHIVE), get("retained")["records"], strict=True
        ):
            host, mask, n, best, ties, example, common, possible, hist = row
            self.assertEqual((host, mask, n), (k, m, len(vs)))
            self.assertEqual(hist[:2], [1, n])
            self.assertEqual(hist[2], n * (n - 1) // 2 - (len(edges) if n == 7 else 0))
            bysize[n, best] += 1

            def permitted(bits):
                # Compute the transitive closure by merging component labels.
                group = {v: i for i, v in enumerate(vs) if bits >> i & 1}
                for x, y in edges:
                    if x in group and y in group and group[x] != group[y]:
                        u, v = group[x], group[y]
                        for z in group:
                            if group[z] == v:
                                group[z] = u
                return len(group) == len({(a, c) for (a, x), c in group.items()})

            self.assertTrue(permitted(example))
            self.assertEqual(example.bit_count(), best)
            self.assertTrue(
                all(
                    not permitted(example | 1 << i)
                    for i in range(n)
                    if not example >> i & 1
                )
            )
            if n == 7:
                self.assertEqual(
                    dict(Counter(s.bit_count() for s in range(128) if permitted(s))),
                    dict(enumerate(hist)),
                )
        self.assertEqual(
            bysize,
            {
                (7, 6): 31,
                (7, 7): 90,
                (23, 16): 8,
                (23, 17): 7,
                (24, 8): 189,
                (24, 9): 219,
                (24, 10): 165,
                (24, 11): 59,
                (24, 12): 17,
            },
        )

    def test_ledger(self):
        p = get("ledger")
        self.assertEqual([len(p["forced_bad"]), len(p["conflicts"])], [31, 664])
        self.assertEqual([p["open8"], p["open9"], p["new9"]], [1043, 5918895, 2744])
        self.assertEqual(sum(map(len, p["sampled_open9"].values())), 4660)
        self.assertEqual(sum(map(len, get("check")["pairs"].values())), 103968)
        self.assertEqual(sum(r[2] for v in get("outside").values() for r in v), 15872)
        self.assertEqual(
            sum(
                p["nine"][j]
                for j in ("primary", "lower", "forced", "same_old", "same_new")
            ),
            p["new9"],
        )

    def test_inventory(self):
        self.assertEqual(len(PANELS), len(set(PANELS)))
        self.assertEqual(len(PANELS), 58)
        for name in PANELS:
            self.assertGreater(prior(name + "-seconds", ARCHIVE)["total"], 0)
            self.assertGreater((ARCHIVE / (name + ".json")).stat().st_size, 3)
