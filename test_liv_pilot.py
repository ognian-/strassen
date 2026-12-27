"""Independent controls and complete replay of the LIV assessment evidence."""

import json
import re
import unittest
from collections import Counter
from itertools import combinations, pairwise, permutations, product
from math import comb, prod

from composition import frontier, residuals
from composition.liv_pilot import chronology, cm, codes, cycles, inverse
from composition.liv_pilot.__main__ import BASE, PANELS, serialized


def saved(name):
    return json.loads((BASE / (name + ".json")).read_text())


class Scope(unittest.TestCase):
    def test_extensions(self):
        before = frontier.identifiers(frontier.ROOT / "campaign53.md")
        plan = frontier.ROOT / "campaign54_plan.md"
        self.assertEqual(
            frontier.identifiers(plan),
            before
            | {"primegame", "hodge", "singular-descent", "geometric-compression"},
        )
        self.assertEqual(len(before), 52)
        self.assertIn(("campaign54_plan.md", 52, 4), frontier.check())
        self.assertIn("21 nominal returns", plan.read_text())
        for line in plan.read_text().splitlines():
            row = frontier.ROW.fullmatch(line)
            if row and row[1] in {
                "hodge",
                "primegame",
                "singular-descent",
                "geometric-compression",
            }:
                self.assertIn("campaign54_pilot/", row[3])
        for doc in (
            *frontier.ROOT.glob("campaign54_*.md"),
            frontier.ROOT / "liv_pilot/README.md",
        ):
            for name in re.findall(r"\]\(([^)#]+)", doc.read_text()):
                if (
                    name.startswith(("http", "/"))
                    or "ogi-phylo" in name
                    or "poly_complex" in name
                ):
                    continue
                self.assertTrue((doc.parent / name).exists(), name)

    def test_archive(self):
        self.assertEqual(
            set(PANELS) | {"theory347"}, {p.stem for p in BASE.glob("*.json")}
        )
        self.assertEqual(saved("theory347")["sha256"], cm.SOURCE)
        for k, fn in PANELS.items():
            with self.subTest(k=k):
                self.assertEqual(serialized(fn()), (BASE / (k + ".json")).read_text())


class Cuts(unittest.TestCase):
    def test_caps_and_timing(self):
        def word(v, h):
            names = []
            events = []
            for _ in range(h):
                i = chronology.enabled(v)[0]
                v = chronology.step(v, i)
                names.append(i)
                events.append(chronology.event(v))
            return names, events

        for h in range(1, 21):
            x = (h - 1,) + (0,) * 9
            y = (h,) + (0,) * 9
            self.assertEqual(chronology.clip(x, h - 1), chronology.clip(y, h - 1))
            self.assertNotEqual(word(x, h)[0], word(y, h)[0])
            x = (2, 0, 0, 0, 0, 0, h, 0, 0, 0)
            y = (2, 0, 0, 0, 0, 0, h + 1, 0, 0, 0)
            self.assertEqual(chronology.clip(x, h), chronology.clip(y, h))
            self.assertEqual(word(x, h)[0], word(y, h)[0])
            self.assertNotEqual(word(x, h)[1], word(y, h)[1])
        d = saved("chronology")
        self.assertEqual(d["unique_rules"], 92)
        i, j = d["last_tie"]
        _, states, w, a = chronology.replay()
        self.assertEqual(w[i : i + 91], w[j : j + 91])
        self.assertNotEqual(w[i + 91], w[j + 91])
        self.assertEqual([r["caps"]["joint"] for r in d["windows"][-2:]], [14, 13])
        self.assertEqual([r["fixed_cap"] for r in d["windows"][-2:]], [13, 13])
        for h in (1, 7, 32, 128):
            for i in range(0, 3969, 37):
                n, b = word(chronology.clip(states[i], h + 1), h)
                self.assertEqual(n, list(w[i : i + h]))
                self.assertEqual(b, list(map(bool, a[i : i + h])))

    def test_physical_triples(self):
        d = saved("chronology")["triple"]
        _, _, rules, _ = chronology.replay()
        statuses = Counter()
        for i in range(d["starts"]):
            s = tuple(
                j
                for j, (p, v) in enumerate(zip(d["offsets"], d["indices"]))
                if rules[i + p] != v
            )
            statuses[s] += 1
        self.assertEqual(statuses[()], 0)
        self.assertEqual([statuses[j,] for j in range(3)], [12, 11, 454])
        s = saved("centers")["s32"]
        self.assertEqual(s["failures_by_binary"], {"0": 140, "1": 60})
        self.assertEqual((s["opt"], len(s["names"])), (6, 3))
        self.assertCountEqual(s["names"], s["deletions"])
        c = saved("centers")["collatz"]
        self.assertEqual([r["joint"] for r in c["restricted"]], [5, 6, 7])
        self.assertEqual([r["width"] for r in c["restricted"]], [2, 2, 1])
        for r in c["rows"]:
            for x, y in zip(r["ordinary"], r["ordinary"][1:]):
                self.assertEqual(y, 3 * x + 1 if x & 1 else x // 2)

    def test_jones_by_direct_edits(self):
        """BFS shells in seven coordinates. No square roots or distance transform."""
        origin = list(residuals.almost(True))
        origin[14] = origin[20] = 0  # LIII's line has both o and u zero
        positions = tuple(ord(s) - 97 for s in "adnuxy")
        start = tuple(origin[i] for i in positions) + (0,)
        shell = {start}
        seen = set()
        history = []
        # Directly refine all pairs. Once a pair disagrees it stays separated.
        mask = set(combinations(range(32), 2))
        sign = mask.copy()
        for h in range(10):
            seen.update(shell)
            later = set()
            for v in shell:
                if h < 9:
                    for k, change in product(range(7), (-1, 1)):
                        t = v[k] + change
                        if k == 6 or t >= 0:
                            a = v[:k] + (t,) + v[k + 1 :]
                            if a not in seen:
                                later.add(a)
                if v[3] == 0 and v[-1] >= 0:
                    continue
                for pos, value in zip(positions, v):
                    origin[pos] = value
                y = []
                for j in range(32):
                    origin[2] = j + v[-1]
                    if origin[2] < 0:
                        y.append(None)
                    else:
                        q = residuals.constraints(origin)[10]
                        y.append((q > 0) - (q < 0))
                masks = [None if x is None else abs(x) for x in y]
                mask = {(i, j) for i, j in mask if masks[i] == masks[j]}
                sign = {(i, j) for i, j in sign if y[i] == y[j]}
            history.append(
                (32 - len({j for _, j in mask}), 32 - len({j for _, j in sign}))
            )
            shell = later
        d = saved("edits")
        self.assertEqual(history, list(zip(d["masks"], d["signs"]))[:10])
        self.assertEqual(history[3], (5, 12))
        self.assertEqual(history[7], (23, 32))
        self.assertEqual(history[9], (32, 32))


class Decisions(unittest.TestCase):
    def test_identical_readings(self):
        # Reconstruct the signed offset by actually finding a positive parity
        # representative in a single period, including the odd intermediate.
        data = saved("bridge")["blind"]
        signed = {
            m: (1 if m in data["positive"] else -1)
            for m in data["positive"] + data["negative"]
        }
        table = {}
        for x in range(1, 65):
            bits = []
            y = x
            for _ in range(6):
                odd = y % 2
                bits.append(odd)
                if odd:
                    y = 3 * y + 1
                y //= 2
            table[tuple(bits)] = y * 64 - 3 ** sum(bits) * x
        self.assertEqual(len(table), 64)
        for order, readings in zip(data["orders"], data["signed_offsets"], strict=True):
            for i, expected in enumerate(readings):
                names = order[i:] + order[:i]
                gap = sum(
                    k * table[tuple(u >> a & 1 for a in names)]
                    for u, k in signed.items()
                )
                self.assertEqual(gap, expected)
        self.assertEqual(data["signed_offsets"], [[0] * 6, [0, 16, 0, 0, -16, 0]])
        # Verify the response on the whole menu and both orientations.
        for names in permutations(range(6)):
            gain = sum(
                k * table[tuple(u >> a & 1 for a in names)] for u, k in signed.items()
            )
            self.assertEqual(gain, 16 * signed.get(sum(1 << a for a in names[-3:]), 0))

    def test_adaptive_obstruction(self):
        # Generate the 30 supports by walks on the five labels, independently
        # of the incidence-kernel enumeration in the checker.
        data = saved("bridge")["tied"]
        weights = dict(zip(data["masks"], data["weights"], strict=True))
        self.assertEqual(sum(weights.values()), 100)
        graph_words = {
            u: "".join(str((u >> int(i)) & 1) for i in "01122303324") for u in weights
        }
        channels = {
            u: {"".join(w[j] for j in c) for c in combinations(range(11), 9)}
            for u, w in graph_words.items()
        }
        adjacent = {
            u: {v for v in weights if u != v and channels[u] & channels[v]}
            for u in weights
        }
        for c in data["short"]:
            self.assertEqual(sum(weights[u] for u in c), 50)
            self.assertTrue(all(not adjacent[u].intersection(c) for u in c))
            # Exhaust the remaining colours by ordinary integer masks.
            remaining = sorted(weights.keys() - set(c))
            pairs = [
                (i, j)
                for i, j in combinations(range(len(remaining)), 2)
                if remaining[j] in adjacent[remaining[i]]
            ]
            self.assertTrue(
                any(
                    all((m >> i ^ m >> j) & 1 for i, j in pairs)
                    for m in range(1 << len(remaining))
                )
            )
        covered = Counter()
        for k, *clique in data["clique_cover"]:
            for a, b in combinations(clique, 2):
                self.assertIn(b, adjacent[a])
            for u in clique:
                covered[u] += k
        self.assertTrue(all(covered[u] >= weights[u] for u in weights))
        self.assertEqual(sum(r[0] for r in data["clique_cover"]), 50)

        moves = {}
        for a, b, c, d, e in permutations(range(5)):
            for walk in ((a, b, c, d, a), (a, b, c, a, d, e, a)):
                step = {}
                for j, (s, t) in enumerate(pairwise(walk)):
                    edge = 32 + (1 << s) + (1 << t)
                    step[edge] = (-1) ** j
                    step[63 - edge] = -step[edge]
                key = frozenset(step)
                if key in moves:
                    continue
                moves[key] = step
                for mask in range(64):
                    if mask.bit_count() <= 2:
                        self.assertEqual(
                            sum(k for u, k in step.items() if u & mask == mask), 0
                        )
                changes = [
                    sum(step.get(u, 0) for u in group) for group in data["short"]
                ]
                self.assertGreater(max(changes), min(changes))
                self.assertTrue(
                    all(2 * w > abs(step.get(u, 0)) for u, w in weights.items())
                )
        self.assertEqual(len(moves), 30)
        choices = Counter(
            sum(all(u not in s for u in q) for s in moves)
            for q in combinations([u for u in weights if u >= 32], 4)
        )
        self.assertEqual(choices, {1: 195, 3: 15})
        self.assertEqual(data["laws"], 1 + 2 * len(moves))

    def test_inverse(self):
        # Track the last rank of an alternating permutation. Check exact
        # descent counts without enumerating the permutations as in C++.
        def count(n, J):
            v = [1]
            for i in range(1, n):
                v = [sum(v[j:] if i in J else v[:j]) for j in range(i + 1)]
            return sum(v)

        data = saved("bridge")
        for b in data["ballot"]:
            p = b["p"]
            self.assertEqual(b["sup"], count(p + 1, set(range(1, p + 1, 2))))
        self.assertEqual(data["inverse"][-1]["paid"]["sup"], 1114)
        self.assertEqual(data["inverse"][-1]["dyck"]["sup"], 272)
        for panel in data["routes"]:
            p = panel["p"]
            width = 2 * p
            order = list(range(width))
            queries = []
            for sample in panel["samples"]:
                for k in sample["swaps"]:
                    order[k], order[k + 1] = order[k + 1], order[k]
                self.assertEqual(order, sample["order"])
                for root in sample["roots"]:
                    queries.append(
                        sum(1 << i for i in (order * 2)[p + root : width + root])
                    )
            # Use a primitive histogram built from a different, generally
            # crossing matching. Reconstruct the signed mass at every mask.
            pairs = tuple(zip(range(p), range(p, 2 * p)))

            def signed(u, pairs=pairs):
                return prod(((u >> i) & 1) - ((u >> j) & 1) for i, j in pairs)

            answers = inverse.reconstruct(p, queries)
            self.assertEqual(len(answers), comb(width, p))
            for u, row in answers.items():
                self.assertEqual(
                    signed(u), sum(signed(queries[i]) * v for i, v in row.items())
                )


class Transfers(unittest.TestCase):
    def test_priors_and_rates(self):
        d = saved("codes")
        self.assertEqual(len(d["enumeration"]["winners"]), 56)
        self.assertEqual(d["enumeration"]["lists"], {"2": 8, "3": 48})
        self.assertEqual(d["independent"]["ternary"], 23995)
        self.assertEqual(d["pilot"]["contracted"], {"7": 5, "9": 3, "15": 3})
        self.assertEqual(d["pilot"]["reverse"]["3"], [6, 2, 2])
        z = d["priors"]
        for i, j in combinations(range(6), 2):

            def laws(masks, i=i, j=j):
                return sorted((u >> i & 1, u >> j & 1) for u in masks)

            self.assertEqual(laws(z["positive"]), laws(z["negative"]))
        W, _, graph = codes.channel(codes.PILOT)
        for sign, short in z["short_nines"].items():
            heavy = z["positive" if int(sign) == 1 else "negative"]
            light = z["negative" if int(sign) == 1 else "positive"]
            self.assertTrue(codes.proper_tail(graph, W, set(short)))
            self.assertEqual(
                sum(
                    (2 + (u in heavy) - (u in light)) * (1 if u in short else 2)
                    for u in W
                ),
                58,
            )
        vals = [
            sum(comb(W[u], k) for u in z["positive"])
            - sum(comb(W[u], k) for u in z["negative"])
            for k in range(6)
        ]
        self.assertEqual([v % 3 for v in vals], [0, 0, 0, 0, 0, 2])

    def test_primitive_and_derivative(self):
        # h1*h2-h1*h3 has zero sum but nonzero product with the ample class.
        x = {3: 1, 5: -1}
        self.assertEqual(sum(x.values()), 0)
        self.assertEqual(cycles.lower({15 ^ u: v for u, v in x.items()}), {4: 1, 2: -1})
        r = saved("cycles")["sizes"][-1]
        self.assertEqual(
            r["primitive"], {"2": 1, "6": 31, "12": 57, "60": 42, "420": 1}
        )
        self.assertEqual(r["derivative"], {"2": 121, "4": 10})
        self.assertEqual(r["reachable"], 12618)
        for k, v in (("shared", 210), ("rotation_only", 120), ("tl_only", 266)):
            self.assertEqual(r["edges"][k]["tl_excess"], {"0": v})
        self.assertEqual(r["edges"]["shared"]["witnesses"]["detour"]["path"], [7, 9, 8])

    def test_cm_two_dual_lattices(self):
        d = saved("cm")
        self.assertEqual(d["products"][1]["gram"], [[8, 0], [0, 8]])
        self.assertEqual(d["products"][1]["direct"], [[4, 0], [0, 4]])
        self.assertEqual(d["square"]["surface"], [-4, 0])
        self.assertEqual(cm.pairing(2, {15: 1}, cm.basis(2)[0]), 1)
        # Topological projection above need not be an algebraic probe.
        for p in range(1, 6):
            a, b = cm.basis(p)
            self.assertEqual((a[0], b[1]), (1, -1))
            self.assertFalse(a.keys() & b.keys())


if __name__ == "__main__":
    unittest.main()
