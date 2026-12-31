"""Small independent checks on the LX horizon calculations."""

import json
import unittest
from collections import Counter
from itertools import chain, combinations, pairwise, product
from math import gcd
from pathlib import Path

import numpy as np

from composition.fiftyeight.calibrations_joint import receiver
from composition.fiftynine import quotalift
from composition.fiftyseven import horizons_advice as adv
from composition.fiftyseven import nivenwalk
from composition.sixty import horizons_assoc as assoc
from composition.sixty import horizons_contact as contact
from composition.sixty import horizons_integral as integral
from composition.sixty import horizons_lags as lags
from composition.sixty import horizons_meta as meta
from composition.sixty import horizons_polygon as polygon
from composition.sixty import horizons_prime as prime
from composition.sixty import horizons_sensors as sensors


def saved(suffix=""):
    p = Path(__file__).parent / "artifacts" / "campaign60" / f"horizons{suffix}.json"
    return json.loads(p.read_bytes())


class Horizons(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.data = saved()
        cls.rings = saved("_sensors")["sensors"]

    def test_channels(self):
        for trial in self.data["roster"]["graph"]:
            n = trial["scale"]
            self.assertEqual(trial["gate"], n + 1)
            A, B, tie, beyond = trial["lanes"]
            self.assertEqual(A[-1], [[[1], [1, 3, 5]], [[1], [1]]])
            self.assertEqual(B[-1], [[[2], [2, 3, 6]], [[2], [2]]])
            self.assertEqual(tie[-1][0][0], [1, 2])
            self.assertEqual(beyond[-1][0][0], [1])
            # Every response after a revealed lane is determined. A fixed
            # second sensor leaves both legal quotas at the opposite blank.
            for lane, probe in product(range(2), repeat=2):
                observations = [
                    (q if lane == probe else None, tuple(A[-1][0][q])) for q in range(2)
                ]
                self.assertEqual(
                    len({x for x, y in observations}) == len(set(observations)),
                    lane == probe,
                )

    def test_protected(self):
        for mode, data in self.data["roster"]["issue"].items():
            for pos, group, init, offer in data["policy"]:
                self.assertLessEqual(offer[0], 7)
                self.assertEqual(len(set(offer[1:])), 3)
                if init:
                    self.assertLessEqual(init[0], 7)
            for k, delta, cuts, initial in data["totals"]:
                self.assertEqual(sum(cuts), k)
                self.assertTrue(all(x <= 2 + delta for x in cuts[:4]))
                self.assertLessEqual(cuts[4], 2 + delta + (mode == "recent"))
                self.assertGreaterEqual(min(initial), k - (mode == "first"))
                self.assertEqual(delta, max(0, (k - 10 - (mode == "recent") + 4) // 5))
        # No four-gap list with all gaps <= d+2 has span above 4d+8.
        for k, d, cuts, branches in self.data["roster"]["brackets"]:
            self.assertEqual(sum(cuts), k)
            self.assertGreater(min(branches), 0)
            self.assertGreater(k, 5 * (d - 1) + 11)
            self.assertLessEqual(k, 5 * d + 11)

    def test_endpoints(self):
        for v in self.data["repair"]["reserved"]:
            a = v["a"]
            d = 2 * a + 3

            def state(p, d=d):
                return Counter(quotalift.layer(x, y, d) for x, y in p)

            p = [z.copy() for z in v["early"]]
            self.assertEqual(len(p), a * d + 1)
            self.assertGreaterEqual(min(state(p)[i] for i in range(d)), a)
            p.extend(z.copy() for z in v["late"])
            self.assertEqual(state(p)[d], 2)
            for i, j in v["moves"]:
                p[i][1], p[j][1] = p[j][1], p[i][1]
                q = state(p)
                self.assertLessEqual(q[d], 1)
                self.assertGreaterEqual(min(q[i] for i in range(d)), a)
            self.assertEqual(q, dict.fromkeys(range(d), 3 * a - 1))
            self.assertEqual(len(v["moves"]), 4 * a * a + 3 * a - 4)
        self.assertEqual(
            sorted(len(v[-1]) for v in self.data["repair"]["chain"]), [0] * 5 + [4] * 2
        )
        for d, b, _, steps in self.data["repair"]["staircase"]:
            self.assertEqual(steps[-1], [3] * d + [0])
            self.assertTrue(all(min(t[:d]) > 0 and t[d] <= b for t in steps[1:]))
        for w, menu in self.data["repair"]["visits"].values():
            for mask, peak, committed, cases in menu:
                self.assertEqual(peak, 3 + bool(mask & 2))
                for j, (actual, plan) in enumerate(cases):
                    self.assertEqual(
                        committed, [a for i, a in enumerate(plan) if mask >> i & 1]
                    )
                    loads = [
                        x + a - b + (t == j)
                        for t, (x, a, b) in enumerate(
                            zip(w, [0, *plan], [*plan, 0], strict=True)
                        )
                    ]
                    self.assertEqual(actual, max(loads))

    def test_counts(self):
        seen = []
        for edge, key in [(0, "zero"), (3, "three")]:
            data = self.data["meta"][key]
            counts = np.array([v[1:] for v in data["counts"]])
            self.assertEqual(
                counts.sum(0).tolist(),
                [20, 2, 2, 2] if edge == 0 else [3170, 122, 122, 23],
            )
            for leaves, z, outcome in data["cases"]:
                if "fail" in outcome:
                    self.assertEqual(outcome["tally"][-1], 0)
                    continue
                seen.append([edge, leaves, z])
                proposals = outcome["candidates"]
                self.assertEqual(
                    sorted(q for q, u, v in proposals),
                    [i for i, w in enumerate(z, 1) if w],
                )
                for q, u, v in proposals:
                    self.assertTrue(meta.checkslot(edge, tuple(leaves), z, q, u, v))
        partial = saved("_subtract")["subtract"]
        self.assertEqual([row[:3] for row in partial], seen)
        leftovers = [z for t, leaves, z, rejected, cases in partial if rejected is None]
        answers = saved("_last")["last"]
        self.assertEqual(leftovers, [z for z, n, split, hits in answers])
        self.assertEqual([n for z, n, split, hits in answers], [3549, 3097])
        for z, n, split, hits in answers:
            self.assertEqual(hits, [])
            self.assertEqual(sum(m for p, m in split), n)
            self.assertEqual([p for p, m in split], [4, 5, 32])
        for edge, leaves, z, rejected, cases in partial:
            for label, count, miss, winner in cases:
                failures = sum(c for probe, c in miss)
                self.assertLessEqual(failures + bool(winner), count)
                if rejected == label:
                    self.assertEqual(failures, count)
                if winner:
                    self.assertTrue(
                        meta.checkslot(edge, tuple(leaves), z, label, *winner)
                    )
        self.assertEqual(
            self.data["meta"]["flags"][-1],
            [[0, 177200], [177200, 172320], [349520, 167616]],
        )

    def test_priority(self):
        w = prime.register()
        for block in self.data["prime"]:
            rows = adv.windows(w, block["start"])
            trials = [adv.boxes(rows, h, k, 2) for h, k in ((64, 33), (128, 64))]
            self.assertEqual([x[0] for x in trials], block["costs"])
            S, L = [adv.graph(a, b) for _, a, b in trials]
            J = [x | y for x, y in zip(S, L, strict=True)]
            code = block["code"]
            self.assertEqual(code["cost"], 132 if block["start"] == 73728 else 128)
            self.assertEqual(
                sorted(chain.from_iterable(chain.from_iterable(code["bits"]))),
                list(range(128)),
            )
            # Each individual erasure leaves the two independent differences.
            for erase in (7, 52, 8, 53):
                messages = {}
                for a, pair in enumerate(code["bits"]):
                    for b, ids in enumerate(pair):
                        obs = tuple(
                            val
                            for k, val in ((7, a), (52, a), (8, b), (53, b))
                            if k != erase
                        )
                        self.assertNotIn(obs, messages)
                        messages[obs] = ids
                        self.assertTrue(
                            all(not (J[x] >> y & 1) for x, y in combinations(ids, 2))
                        )
                    if code["stop"][a]:
                        self.assertTrue(
                            all(
                                not (S[x] >> y & 1)
                                for x, y in combinations([*pair[0], *pair[1]], 2)
                            )
                        )
            for g, vertices in zip((S, L, J), block["cliques"], strict=True):
                self.assertTrue(
                    all(g[x] >> y & 1 for x, y in combinations(vertices, 2))
                )
            sensor = block["sensor"]["arbitrary"]
            for name in ("best", "earliest", "witness"):
                if not sensor[name]:
                    continue
                i, j, good = sensor[name]
                pick = np.isin(rows[:, j] - rows[:, i], good)
                sides = [
                    sum(1 << int(i) for i in np.flatnonzero(c)) for c in (pick, ~pick)
                ]
                if name == "best":
                    price = sum(x.bit_count() * (2 - prime.mono(S, x)) for x in sides)
                    self.assertEqual(price, sensor["mincost"])
                e = [0] * 128
                if name == "earliest":
                    for _, a, b in trials:
                        e = [
                            p | q
                            for p, q in zip(
                                e, adv.graph(a[:, :j], b[:, :j]), strict=True
                            )
                        ]
                g = [e[k] | (J[k] & sides[int(not pick[k])]) for k in range(128)]
                self.assertIsNotNone(prime.split(g, (1 << 128) - 1))

    def test_harmonics(self):
        data = self.data["integral"]
        counts = Counter()
        for n, t, v in data["congruences"]:
            counts[t] += v
        self.assertEqual(
            counts, {"pairing": 4283294, "integral": 240912, "doubled": 258763}
        )
        for n in (1, 2):
            # Literal Walsh synthesis. Each exception misses zero. For one
            # exception an odd correction forbids integrality at the origin.
            W = np.ones((8, 4), int)
            W[1 : n + 1, 0] -= 4
            H = np.array(
                [[(-1) ** ((i & j).bit_count()) for i in range(8)] for j in range(8)]
            )
            self.assertEqual(bool(np.any((H @ W) % 8)), n == 1)
            self.assertEqual(W[1].sum(), 0)
        self.assertEqual([len(s["chosen"]) for s in data["stocks"]], [18, 25, 32])
        for s in data["stocks"]:
            self.assertFalse(s["unrepaired"])
            r = s["states"] + 2
            self.assertGreaterEqual(s["floor"], (r + r * (r - 1) // 2).bit_length() - 2)
            entries = {134: 2283, 431: 23320, 1432: 396816}[r]
            self.assertEqual(s["floor"], (entries - 1).bit_length())
        s = data["stocks"][0]
        A, base = receiver(6)
        slots = [*s["entrants"], *s["chosen"]]
        R = integral.om.exact(A[slots], integral.om.inverse(A[base], bits=2)) % 2
        sig = [sum(int(x) << i for i, x in enumerate(row)) for row in R.T] + [1, 2]
        self.assertEqual(
            len({0, *sig, *(x ^ y for x, y in combinations(sig, 2))}),
            1 + 134 + 134 * 133 // 2,
        )
        lost, extra, u = s["index_three_divisor"]
        self.assertTrue(np.any(A @ u % 3))
        self.assertFalse(
            np.any(A[[v for i, v in enumerate(base) if i not in lost] + extra] @ u % 3)
        )

    def test_planes(self):
        data = saved("_planes")["planes"]
        self.assertEqual(len(data["checks"]), 119)
        prices = Counter()
        for ids, wedge, d, n, literal in data["checks"]:
            z = 0
            for i in ids:
                z ^= data["values"][i]
            self.assertEqual(z, wedge)
            self.assertEqual(d, 1 + bool(z))
            self.assertEqual(literal is None, bool(z))
            prices[len(ids), d] += 1
        self.assertEqual(prices[2, 1], 7)
        self.assertEqual(prices[3, 1], 7)
        normal = data["normal"]
        self.assertEqual(len(normal["families"]), 128)
        for t, k, x in normal["families"]:
            self.assertEqual(k, 8 * (1 - t.bit_count() % 2))
            # Directly check the directional derivatives, independent of
            # the matrix Walsh calculation used to prepare the archive.
            for r in range(1, 8):
                self.assertEqual(
                    {((x[z] ^ x[z ^ r]) & r).bit_count() % 2 for z in range(8)},
                    {t >> (r - 1) & 1},
                )
        for name, rec in normal["tests"].items():
            t = int(name)
            self.assertEqual(
                [x[0] for x in rec["saturation"]], [1] + [1 + bool(t)] * 28
            )
            N = rec["signed_tags"]
            self.assertEqual(sum(sum(row) for row in N), 0)
            self.assertEqual(sum(sum(map(abs, row)) for row in N), 70)
            for r in range(1, 8):
                B = [
                    w
                    for w in range(8)
                    if not sum(
                        N[g][z]
                        for g, z in product(range(8), repeat=2)
                        if ((g & r).bit_count() + (z & w).bit_count()) % 2
                    )
                ]
                self.assertEqual(
                    B,
                    [
                        w
                        for w in range(8)
                        if (r & w).bit_count() % 2 == t >> (r - 1) & 1
                    ],
                )

    def test_lag_damage(self):
        W = sensors.populations()
        for hidden, rec in enumerate(saved("_lags")["lags"]):
            source, T, groups, pairs, labels, P, D, weights = lags.setup(hidden, W)
            self.assertEqual(sum(weights.values()), 1894)
            self.assertEqual(len(groups), 60)
            self.assertEqual(len(pairs), 34 if hidden else 230)
            for i, (_, cost, miss, witness) in enumerate(rec["examples"]):
                ((u, k), (v, j)), (r, s, a, b, t) = witness
                self.assertEqual([source[u], source[v]], [k, j])
                self.assertEqual([labels[i][0], labels[i][1]], rec["examples"][i][0])
                self.assertEqual([cost, miss], [D[i].min(), (D[i] == 0).sum()])
                x, y = P[i, T.index(u)].copy(), P[i, T.index(v)].copy()
                if r >= 0:
                    x[r], x[s] = x[s], x[r]
                if a >= 0:
                    y[a], y[b] = y[b], y[a]
                self.assertTrue(
                    all(
                        left == right or h == t
                        for h, (left, right) in enumerate(zip(x, y, strict=True))
                    )
                )
            self.assertEqual(
                sum(m * f for m, n, f, c in rec["ordered"][1]), 1856 if hidden else 2066
            )
            self.assertEqual(sum(len(s) for m, n, f, s in rec["ordered"][1]), 7)
            if hidden:
                bad = [set(np.flatnonzero(d < 2)) for d in D[3:]]
                self.assertEqual(list(map(len, bad)), [2, 1, 3])
                self.assertEqual(len(set.union(*bad)), 6)
                self.assertEqual(rec["census"][1][-1][3], [[3, 4, 5]])
            else:
                self.assertEqual(rec["census"][1][-1][1], 198)

    def test_octal(self):
        archive = saved("_assoc")["assoc"]
        self.assertEqual(archive["polar_events"], 7 * 6 * 4)
        readings = archive["readings"]
        self.assertEqual(readings["polar"]["visible"], [0, 0, 28, 0, 0, 28, 0])
        self.assertEqual(len(readings["polar"]["reversed"]), 34)
        for side in ["left", "right"]:
            self.assertEqual(readings[side]["visible"], [34] * 7)
        hidden = archive["hidden"]
        self.assertEqual(hidden["clean"], 2350)
        self.assertEqual(len(hidden["installed"]), 12)
        self.assertEqual({len(p[-1]) for p in hidden["installed"]}, {8})
        # The late full four-channel answer distinguishes even when the
        # chart and the order of the three name bits are undisclosed.
        reads = hidden["installed"][0][-1]
        left, right = assoc.table()

        def responses(w):
            bits = [(w >> j ^ w >> ((j + 1) % 14)) & 1 for j in range(14)]
            triples = list(
                zip(bits, bits[1:] + bits[:1], bits[2:] + bits[:2], strict=True)
            )
            for basis, T in product([(1, 2, 4), (4, 2, 1)], (left, right)):
                names = [
                    sum(x * y for x, y in zip(z, basis, strict=True)) for z in triples
                ]
                yield [
                    sum(
                        T[q // 13 + 1, x, names[(i + q % 13 + 1) % 14]]
                        for i, x in enumerate(names)
                    )
                    for q in reads
                ]

        for x, y in archive["words"]:
            for a, b in product(responses(x), responses(y)):
                changes = tuple((u, v) for u, v in zip(a, b, strict=True) if u != v)
                if len(changes) <= 5:
                    self.assertIsNone(lags.damage(changes))

    def test_contact(self):
        record = self.data["contact"]
        self.assertEqual(contact.bank(4, 1, 2), record["bank"][0])
        for bank in record["bank"]:
            self.assertEqual(bank["price"], bank["m"] + 2 * bank["a"] + bank["b"] + 1)
            self.assertGreaterEqual(min(bank["margin"]), 0)
        for d, l, eta, rows in record["heat"]:
            if l == 5:
                self.assertTrue(all(not any(r[1:]) for r in rows))
            else:
                r = [x[-1] / x[-2] for x in rows]
                self.assertTrue(all(y < x for x, y in pairwise(r)))
                self.assertTrue(all(0 < x[2] < x[1] for x in rows))

    def test_sign_orbits(self):
        for n, count, _, ties, _, _ in self.rings["cyclic"]:
            fixed = sum(2 ** (gcd(n, j) - ((n // gcd(n, j)) % 2)) for j in range(n))
            self.assertEqual(fixed, n * count)
            self.assertFalse(ties)
            if n <= 10:
                words, ends, menus = sensors.measurements(n)
                self.assertEqual(count, len(words))
                self.assertEqual(count, len(set(zip(ends, *menus, strict=True))))
        self.assertEqual(
            [len(x["choice"]) for x in self.rings["prices"]],
            [0] * 4 + [1, 2, 1, 2, 2, 3, 2, 4],
        )
        self.assertEqual(self.rings["binary"][:3], [[3, 6], [5, 30], [7, 98]])
        for t in self.data["origin"]["damage"]:
            self.assertEqual(t["track"][-1][1:], [0, 0])
            self.assertEqual(t["subsets"], [1, 21, 231][t["deleted"]])

    def test_ring_schedules(self):
        for even, profiles in self.rings["physical"]:
            self.assertEqual(sum(v[1] for v in profiles), 1894)
            self.assertEqual(len(profiles), 8 if even else 25)
            for sets, weight, clean, hardened in profiles:
                self.assertGreater(weight, 0)
                self.assertEqual(clean[1], 98 if even else 210)
                self.assertEqual(
                    hardened[1], (140 if len(sets[1]) == 2 else 126) if even else 252
                )
                for i in range(len(hardened[0])):
                    for group in sets:
                        if not group:
                            continue
                        components = {z: {z} for z in group}
                        for j, (u, v) in enumerate(hardened[0]):
                            if i != j and u in group and v in group:
                                merged = components[u] | components[v]
                                for w in merged:
                                    components[w] = merged
                        self.assertEqual(components[group[0]], set(group))
        self.assertEqual([v[2] for v in self.rings["locked"]], [2, 2, 4, 55])
        self.assertEqual(
            [v[1][0] for v in self.rings["mode"]], ["457/2", "197", "175", "159"]
        )
        self.assertEqual(
            [sum(n for t, n in v[3] if t < 48) for v in self.rings["paths"]],
            [41, 65, 61, 61],
        )

    def test_switch_and_width(self):
        rec = self.rings["switches"]
        self.assertEqual(rec["counts"][-1][:2], [2**47, 17912])
        self.assertEqual(rec["survivors"], [1])
        for r, (M, n, a, b) in enumerate(rec["counts"], 2):
            self.assertEqual(n, a + 2 * b)
            if M > 8192:
                break

            def admissible(k, r=r):
                P = [k] * r
                for j in range(r):
                    t, c = divmod(P[j] + 1, 8)
                    if c > 2:
                        return False
                    for i, u in enumerate([8, 10, 9, 10, 8]):
                        if i + j < r:
                            P[i + j] -= t * u
                return True

            self.assertEqual(sum(map(admissible, range(1, M, 2))), n)
        x, y = self.rings["cubic"]["raw"]

        def counts(x):
            return Counter(tuple((x + x)[i : i + 4]) for i in range(16))

        self.assertEqual(counts(x), counts(y))
        for t in range(16):
            self.assertEqual(
                sum(a * b for a, b in zip(x, x[t:] + x[:t], strict=True)),
                sum(a * b for a, b in zip(y, y[t:] + y[:t], strict=True)),
            )
        self.assertEqual(self.rings["cubic"]["counts"], [[10, 2, 2, 3], [10, 2, 1, 2]])

    def test_anonymous(self):
        proof = self.data["polygon"]["anonymous"]
        for seq, parents in proof["paths"]:
            p = seq[-1]
            self.assertTrue(all(x % p for x in seq[:-1]))
            for i, (l, r, sign) in enumerate(parents, 1):
                self.assertLess(max(l, r), i)
                self.assertEqual(seq[i], seq[l] + sign * seq[r])
        # Every nonempty intersection on three punctured squares has at
        # least three seeds. This also bounds a seed-only prohibition missing
        # the full 18-seed sheet in the two eleven-cycle exclusions.
        pts = [a + 4 * b + 16 * c for a, b, c in product(range(3), repeat=3)]
        planes = [
            {x for x in pts if (x & m).bit_count() % 2 == k}
            for m in range(1, 64)
            for k in (0, 1)
        ]
        sizes = {len(Z & T) for Z, T in combinations(planes, 2)}
        self.assertEqual(
            [max(map(len, planes)), max(sizes), min(sizes - {0})], [18, 12, 3]
        )
        self.assertEqual(proof["planes"][-1][1:3], [18, 12])

    def test_polygon(self):
        rec = self.data["polygon"]
        for n, sign, length, rows in rec["other_walks"]:
            best = []
            for word, (pair, triple) in rows:
                self.assertEqual(len(word), length)
                self.assertIn(n - 4, word)
                if pair:
                    self.assertEqual(pair["price"], triple["price"])
                    best.append(pair["price"])
                else:
                    self.assertIsNone(triple)
            goal = {
                (5, 2): None,
                (5, 3): 12 if sign else 18,
                (5, 4): 10 if sign else 15,
                (6, 2): 12,
                (6, 3): 8 if sign else 9,
            }
            self.assertEqual(min(best, default=None), goal[n, length])
        r, A, w = rec["shortest"]
        self.assertEqual((r, len(w)), (13, 13))
        L = list(range(5))
        cuts = {tuple(sorted(L[3:]))}
        for t in w:
            L[t], L[t + 1] = L[t + 1], L[t]
            cuts.add(tuple(sorted(L[3:])))
        needed = {tuple(sorted((i, j))) for i in A for j in set(L) - set(A)}
        self.assertTrue(needed <= cuts)
        signatures = [[int(i in edge) for edge in needed] for i in range(5)]
        self.assertGreaterEqual(
            min(
                sum(x != y for x, y in zip(a, b, strict=True))
                for a, b in combinations(signatures, 2)
            ),
            3,
        )
        self.assertEqual([v["transport"][2] for v in rec["midstream"]], [13, 12, 8, 8])
        self.assertEqual([v["ordinary"][2] for v in rec["midstream"]], [9, 8, 4, 4])
        self.assertEqual(rec["mixed"][:3], [300, 50, "xxS"])
        # Permuting the final two coordinates is an exact home symmetry.
        for mark in (0, 1, "blind"):
            M = polygon.panels(5, mark)
            for sig in M[0, 7].reshape((-1, 2)):
                self.assertEqual(*sig)

    def test_travel(self):
        record = saved("_travel")["travel"]
        self.assertEqual(sum(v for _, s, v in record["codes"] if s == 0), 75)
        self.assertEqual(sum(v for _, s, v in record["codes"] if s == 1), 30)
        for tag in ("0", "1"):
            self.assertEqual([len(x) for h, k, x in record[tag]["reject"]], [13, 31])
        self.assertEqual(
            [row[:2] for row in record["winners"]], [[8, 5], [7, 6], [6, 9]]
        )
        for n, h, path, cuts in record["winners"]:
            layout = list(range(5))
            masks = {sum(1 << j for j in layout[3:])}
            for p in path:
                layout[p], layout[p + 1] = layout[p + 1], layout[p]
                masks.add(sum(1 << j for j in layout[3:]))
            self.assertTrue(set(cuts) <= masks)
            self.assertEqual([n, h], [len(cuts), len(path)])
            self.assertTrue(
                all(
                    sum(((w >> i) ^ (w >> j)) & 1 for w in cuts) >= 3
                    for i, j in combinations(range(5), 2)
                )
            )

    def test_niven(self):
        for name, cases in self.rings["niven"].items():
            client, w, swap = name.split("/")
            m = nivenwalk.GOALS[client]
            for t, price, plan in cases:
                self.assertEqual(price, sum(row[-1] for row in plan))
                self.assertEqual(t, plan[-1][0])
                for j, z, r, c in plan:
                    self.assertIn((r, c, z), nivenwalk.step(j, 0))
                # Direct images, avoiding the closed distance formula.
                readings = {}
                for x in range(8):
                    raw = [(x & r).bit_count() % 2 for j, z, r, c in plan]
                    R = set()
                    for i, j in [
                        (0, 0),
                        *(combinations(range(len(plan)), 2) if int(swap) else []),
                    ]:
                        p = raw.copy()
                        p[i], p[j] = p[j], p[i]
                        R.add(sum(1 << k for k, b in enumerate(p) if b))
                    readings[x] = R
                for i, j in combinations(range(8), 2):
                    if (i ^ j) & m:
                        self.assertGreater(
                            min(
                                (x ^ y).bit_count()
                                for x in readings[i]
                                for y in readings[j]
                            ),
                            int(w),
                        )


if __name__ == "__main__":
    unittest.main()
