"""Independent finite checks on the XXV digit, history and path certificates."""

import json
import unittest
from collections import Counter
from itertools import chain, combinations, product
from math import comb, prod
from zlib import decompress

from composition.campaign23 import ARCHIVE as XXIII
from composition.campaign24 import ARCHIVE as XXIV
from composition.campaign25 import ARCHIVE
from composition.twentyfive import exchange, faces, union
from composition.twentyfour import digits as old_digits
from composition.twentyfour import exchange as old_e
from composition.twentyfour import faces as old_faces
from composition.twentyfour import harmonics as old_h
from composition.twentythree.exchange import matrix


def read(name, root=ARCHIVE):
    return json.loads((root / (name + ".json")).read_text())


def unpack(s):
    return decompress(bytes.fromhex(s))


class Tests(unittest.TestCase):
    def test_strict_sextuples(self):
        a = read("digits")
        self.assertEqual(len(a["bases"]), 428)
        for k, r in a["results"].items():
            depth = int(k)
            groups = r["groups"]
            tally = [sum(a["weights"][i] for i in g) for g in groups]
            rows = r["panel"]
            cases = 0
            for z in rows:
                seen = set()
                n = w = 0
                labels = unpack(z["labels"])
                self.assertEqual(6 * z["wins"], len(labels))
                for i in range(0, len(labels), 6):
                    v = labels[i : i + 6]
                    self.assertEqual(tuple(v), tuple(sorted(set(v))))
                    seen.add(v)
                    n += prod(len(groups[j]) for j in v)
                    w += prod(tally[j] for j in v)
                self.assertEqual([len(seen), n, w], [z["wins"], z["classes"], z["mass"]])
                cases += bool(n)
            self.assertEqual(sum(sum(v[-1]) for v in r["visits"]) * 7, r["checks"])
            self.assertEqual(
                r["total"], sum(rows[j]["classes"] * wt for i, wt, j, p, t in r["visits"])
            )
            self.assertEqual(r["mass"], sum(rows[j]["mass"] * wt for i, wt, j, p, t in r["visits"]))
            self.assertEqual(
                (len(rows), cases, r["paths"], r["total"], r["mass"]),
                (40, 38, 592, 15206080, 69348450736)
                if depth == 2
                else (42, 36, 480, 831648, 6078830048),
            )
            for i, wt, j, p, t in r["visits"]:
                self.assertEqual(sum(t), rows[j]["wins"])
                if p:
                    self.assertEqual((p[1][0], min(p[1][1:]) > depth), (depth, True))
        x = a["results"]["3"]
        entry = x["visits"][12]
        self.assertEqual(entry[3][0], [25, 68, 70, 133, 208, 222])
        item = next(v for v in old_digits.histories() if v[0] == 10)
        self.assertEqual(item[3], 20)
        check = old_digits.replay(item[5], item[6], x["panel"][0]["example"], a["bases"])
        self.assertEqual(json.loads(json.dumps(check)), entry[3])

    def test_direction_obstruction(self):
        f = read("faces")
        self.assertEqual(len(f["types"]), 167)
        self.assertEqual(sum(q[1] for q in f["types"]), 4958)
        piles = [Counter(), Counter()]
        for i, j, m, raw, full in f["answers"]:
            a, b = f["types"][i], f["types"][j]
            self.assertEqual(m, a[1] * b[1] if i != j else comb(a[1], 2))
            self.assertTrue(all(((x >> 25) & 1) * a[2] + ((x >> 26) & 1) * b[2] & 1 for x in raw))
            for d, values in enumerate([[[x] for x in raw], full]):

                def accepts(item, is_right):
                    pairs = (a, b)[is_right][d + 3]
                    p = [(faces.swap(x) if is_right else x) & ((1 << 26) - 1) for x in item]
                    return (p if d else p[0]) in pairs

                hits = [[accepts(item, side) for side in range(2)] for item in values]
                self.assertFalse(any(all(t) for t in hits))
                piles[d][tuple(any(v) for v in zip(*hits))] += m
        self.assertEqual(sum(piles[0].values()), comb(4958, 2))
        self.assertEqual([x[True, True] for x in piles], [2621183, 644545])
        _, _, _, _, orders, rows, _ = old_faces.blank()
        powers = list(chain.from_iterable(orders))
        # Direct literal equations in independently assembled sparse columns.
        for i, j, m, raw, full in f["answers"][::1000]:
            ca, cb = [
                old_faces.column(f["types"][k][0], powers) if k < 166 else [z[14] for z in rows]
                for k in (i, j)
            ]
            for x, y in full:
                vector = [
                    v + 4 * (x >> h & 1) + 8 * (y >> h & 1)
                    for h, v in enumerate(f["mark"] + [0, 0])
                ]
                self.assertTrue(
                    all(
                        sum(v * w for v, w in zip(vector, [*r[:14], *r[15:], a, b])) % 16 == 0
                        for r, a, b in zip(rows, ca, cb)
                    )
                )

    def test_two_generators(self):
        a = read("incidence")
        self.assertEqual(a["control"], [50, 71, 1130])
        for name, expected in [
            ("incidence", [56310, 2923, 4814, 91]),
            ("digits", [5684, 431, 451, 2]),
        ]:
            ledger = a[name]["data"]
            total = ledger["cost"]
            ties = 0
            for key, x, y, z, c in ledger["supports"]:
                both = {u | v | w for u, v, w in product(x, y, z)}
                minimal = {t for t in both if not any((t & r) == r and r != t for r in both)}
                self.assertEqual(set(c), minimal)
                self.assertEqual(len(c), 1)
                ties += len(z) > 1 and z[0].bit_count() == z[1].bit_count()
            self.assertEqual([total["stacks"], total["both"], total["joint"], ties], expected)
        effects = Counter()
        for i, b, readings in a["incidence"]["cases"]:
            self.assertEqual(len(unpack(b)), 2 * 256 * 6)
            for d, row in enumerate(readings, 1):
                e = [u for u, v in row]
                self.assertTrue(all(u == sum(v) for u, v in row))
                effects[d] += e[3] != 0 and not any(e[:3])
        self.assertEqual([effects[i] for i in (1, 2, 3)], [0, 2, 4])
        self.assertEqual(len(a["digits"]["cases"]), 98)

    def test_decisions(self):
        a = read("rdic")
        self.assertEqual(a["forced"].bit_count(), 28)
        self.assertEqual(a["keys"][15], [2, 15])
        self.assertEqual(len(a["changes"]), 402)
        for m, k in a["supports"]:
            self.assertEqual(m >> 15 & 1, 1 - k)
            self.assertEqual(m & a["forced"], a["forced"])
        self.assertEqual(
            Counter(k for m, k in a["supports"] if m.bit_count() == 40), {0: 113, 1: 132}
        )
        self.assertEqual(len(a["supports"]), 3922)
        r = a["results"][1]
        self.assertEqual(r["fail"], [14, 32, 79, 193, 67, 272])
        self.assertEqual(
            r["examples"]["minimax"], [[0, 2, 16], [1726, 1030, 986], [1498, 1176, 1182], 4, 2]
        )
        for rec in a["results"]:
            for blob, choices, counts in zip(rec["allowed"], rec["masks"], rec["depth"]):
                allowed = unpack(blob)
                masks = unpack(choices)
                self.assertEqual(len(allowed), 44 * comb(47, 3))
                counter = Counter()
                for j, k in enumerate(masks):
                    avail = set(allowed[44 * j : 44 * (j + 1)])
                    need = min(
                        (u.bit_count() for u in range(1, 8) if all(u & m for m in avail)), default=0
                    )
                    self.assertEqual(k.bit_count(), need)
                    if k:
                        self.assertTrue(all(k & m for m in avail))
                    counter[3 if need == 0 else (need - 1).bit_length()] += 1
                self.assertEqual(counts, [counter[t] for t in range(4)])
        prices = [dict(zip(combinations(range(47), 2), t)) for t in a["tables"]]
        for j, triple in enumerate(combinations(range(47), 3)):
            if j % 617 and triple != (0, 2, 16):
                continue
            worst = [[0] * 3 for _ in prices]
            for q in range(47):
                if q in triple:
                    continue
                pairs = list(combinations(sorted((*triple, q)), 2))
                for i, f in enumerate(prices):
                    floor = min(f[u] for u in pairs)
                    for h, x in enumerate(triple):
                        worst[i][h] = max(
                            worst[i][h], min(f[u] for u in pairs if x not in u) - floor
                        )
            code = sum(
                1 << (3 * i + j)
                for i, t in enumerate(worst)
                for j, f in enumerate(t)
                if f == min(t)
            )
            self.assertEqual(unpack(r["minimax"])[j], code)

    def test_harmonic_threshold(self):
        a = read("harmonics")
        self.assertIn([2, 0, 4, 1490], a["digits"]["counts"])
        self.assertTrue(all(v[2] <= 4 for v in a["digits"]["menus"]))
        b = read("harmonics", XXIV)
        row = next(v for v in a["digits"]["menus"] if v[1] == 2 and v[2] == 4)
        x, y, S, V, W = row[-1][4][4]
        self.assertEqual((x // 16384, y // 16384), (x // 16384, x // 16384))
        w, blob = b["ranks"][x // 32768]
        error = old_h.tables(w, unpack(blob), 2)[0]
        indices = old_h.slots(b["menus"][row[0]], x // 16384 % 2)
        d = [error[q] for q in indices]
        left, right = x % 16384, y % 16384
        self.assertEqual(d[left], d[right])
        # Every coefficient of degree <4 agrees, a quartic separates.
        by = [sum(d[left | m] - d[right | m] for m in range(16384))]
        walsh = [d[left | m] - d[right | m] for m in range(16384)]
        for i in range(14):
            z = 1 << i
            for j in range(16384):
                if j & z:
                    a0, b0 = walsh[j ^ z], walsh[j]
                    walsh[j ^ z], walsh[j] = a0 + b0, a0 - b0
        self.assertEqual(walsh[0], by[0])
        self.assertEqual(min(i.bit_count() for i, v in enumerate(walsh) if v), 4)
        self.assertEqual(walsh[S], V - W)
        self.assertEqual(a["wire"]["spectra"]["raw"][0][:2], [1, 3])
        self.assertEqual((a["wire"]["violations"], a["wire"]["flow"]), (56, 521))

    def test_insertion_controls(self):
        z = read("union")
        self.assertEqual(
            [[p[0][-1] for p in row] for row in z["five"]["counts"]],
            [[525, 15160, 15160, 15160], [2900, 15160, 15160, 15160]],
        )
        self.assertEqual(z["controls"]["counts"][1][0][-1], 226)
        for e, q, violations, alias, machine in z["six"]["trials"]:
            self.assertEqual((violations, alias), ([z["six"]["star"]], []))
            self.assertEqual(
                [x[0][0][-1] for x in machine["counts"]], [129, 160] if e else [128, 128]
            )
            self.assertEqual(q[0], 2 if e else 3)
        rows = z["rows"]
        self.assertEqual(
            (sum(r["lower"] for r in rows), sum(r["upper"] for r in rows)), (134396, 154053)
        )
        self.assertEqual(sum(r["base"][2] for r in rows), 827392)
        for k, r in enumerate(rows):
            witness = union.decode(r["clique"])
            self.assertEqual(sum(witness[1::2]), r["initial"])
            chi = dict(zip(witness[::2], witness[1::2]))
            blocks = set()
            gain = 0
            for u, v, selection in r["extra"]:
                self.assertFalse(u in blocks or v in blocks or v in chi)
                self.assertTrue(selection >> 12 and selection & 4095)
                blocks.update([u, v])
                gain += selection.bit_count() - chi[u]
            self.assertEqual(r["initial"] + gain, r["lower"])
            self.assertEqual(len(set(witness[::2])), r["n"])
            self.assertLessEqual(r["lower"], r["upper"])
            top, answers = union.read(r)
            for m, t in enumerate(top):
                self.assertEqual(t, top[t])
                self.assertEqual(t, m | t)
                for j in (0, 3, 7, 9, 12, 13):
                    self.assertEqual(top[m | 1 << j], top[t | 1 << j])
            if k != 2:
                continue
            # Verify source merges and literal transitions for the tightest panel.
            self.assertEqual((r["n"], len(answers)), (4058, 4058))
            for m, response in answers.items():
                table = {}
                for i, (tag, value) in response.items():
                    transitions = tuple(answers[top[m | 1 << j]][i][0] for j in range(14))
                    self.assertEqual(
                        table.setdefault(tag, (value, transitions)), (value, transitions)
                    )
            previous = read("harmonics", XXIV)
            for c in [0, 2, 6]:
                w, blob = previous["ranks"][c]
                for d in (2, 3):
                    f = old_h.tables(w, unpack(blob), d)[0]
                    indices = old_h.slots(previous["menus"][k], 0)
                    for m, t in enumerate(top):
                        b = answers[t][c][1] >> (d - 2) & 1
                        costs = [abs(f[indices[m | 1 << i]]) for i in [12, 13]]
                        self.assertEqual(costs[b], min(costs))

    def test_routes(self):
        p = read("paths")
        self.assertEqual((p["ties"], len(p["examples"])), (4504, 521))
        self.assertEqual([min(x["rule"]) for x in p["records"]], [56, 66, 64, 56, 74, 64])
        self.assertTrue(all(min(x["dense"]) == 196 for x in p["records"]))
        for tag in ["rule", "root0_10", "root1_10", "root0_best", "root1_best"]:
            self.assertEqual(p["probes"][tag]["pairs"], {"6": 320})
            self.assertEqual(p["probes"][tag]["single"], [])
        raw = {r["mask"]: r for r in p["records"]}
        mirror = read("paths", XXIII)["geometry"]["mirror"]
        for m, g in raw.items():
            n = sum(1 << (-i % 4) for i in range(4) if m >> i & 1)
            for b in (0, 1):
                self.assertEqual(
                    g["plans"][b]["distance"],
                    [raw[n]["plans"][1 - b]["distance"][i] for i in mirror],
                )
                for j, word, cost in g["plans"][b]["routes"]:
                    self.assertEqual(sum(cost), g["plans"][b]["distance"][j])
                    self.assertEqual([word[0], word[-1]], [g["plans"][b]["root"], j])
        for m, root, j, bill, k, a, b, z in p["examples"]:
            self.assertEqual(a[:k], b[:k])
            self.assertNotEqual(a[k], b[k])
            self.assertEqual(a[0], b[0])
            self.assertEqual(a[-1], b[-1])

    def test_beyond_six(self):
        a = read("exchange")
        self.assertEqual(a["control"][0][1], [36, 38])
        self.assertEqual(a["control"][1][0], [[1, 1], 18, 15])
        self.assertEqual(a["placements"], sum(r[-1] for r in a["records"]))
        by = Counter()
        for tag, class_, n in a["records"]:
            by[class_] += n
        self.assertEqual([by[str(i)] for i in (2, 3, 6, 7, 28)], [33514, 1046, 211, 5, 22])
        self.assertEqual((len(a["conjugacies"]), len(a["late"])), (40, 4))
        for (word, x, y), (w, c, d, counts, modes, ranks), support in a["late"]:
            self.assertEqual(len(w), len(word))
            self.assertTrue(any(f == h != g for f, g, h in zip(w, w[1:], w[2:])))
            self.assertEqual([sum(q) for q in ranks], [x, y])
            self.assertEqual(
                modes, [list(old_e.schedule(word, i, j)) for i, j in product(range(3), repeat=2)]
            )
            self.assertTrue(
                all(not any(f == h != g for f, g, h in zip(m, m[1:], m[2:])) for m in modes)
            )
        maps = tuple(map(matrix, read("paths", XXIII)["geometry"]["maps"]))
        for b in a["bills"]:
            if b["category"] not in ("6signed", "late1"):
                continue
            p, q = [tuple((i, tuple(map(tuple, v))) for i, v in b[k]) for k in ("p", "q")]
            h, g = exchange.probes(p, q, maps, "fixed")
            self.assertEqual(h[0]["modes"], g[0]["modes"])
            w, x, y = b["first"]
            self.assertEqual([h[1](w), g[1](w)], [x, y])
            if b["category"] == "late1":
                self.assertEqual((len(w), x, y), (28, 44, 45))
            else:
                for n in range(1, 6):
                    for z in product(old_e.ALPHABET, repeat=n):
                        self.assertEqual(h[1](z), g[1](z))
