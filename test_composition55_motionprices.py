"""Independently replay the private-site and tariff claims on physical cuts."""

import json
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from unittest import TestCase

from composition.campaign55 import ARCHIVE
from composition.fiftyfive._motionprivate import lower
from composition.fiftyfour.walkbits import crossings
from composition.liv_pilot.punctures import (
    balanced,
    cells,
    conjugacy,
    necklace,
    reduce_word,
    spatial,
)


def classes():
    sites = [p for p, *_ in cells(3)]
    groups = defaultdict(list)
    for w in balanced(3):
        e = spatial(w)
        word = reduce_word(crossings(e, sites))
        groups[tuple(sorted(e))].append((word, necklace(e)))
    return list(groups.values())


def statistics(group, menu, free):
    """Project raw ray letters, checking sufficiency without any obstruction list."""
    local = {j: 1 << i for i, j in enumerate(menu)}
    words = [[(local[abs(v)], v) for v in w if abs(v) in local] for w, _ in group]
    goal = len({v for _, v in group}) if free else len(group)
    reduce = conjugacy if free else reduce_word
    used = sum({bit for w in words for bit, _ in w})

    @cache
    def stats(mark):
        ans = [reduce(v for b, v in w if b & mark) for w in words]
        lengths = [len(t) for t in ans]
        return len(set(ans)) == goal, sum(lengths), max(lengths)

    return used, stats


def menu_costs(groups, menu, free):
    """Full outgoing sum and maximum, indexed by subset and final inserted bit."""
    m = len(menu)
    weights = defaultdict(int)
    peaks = defaultdict(int)
    for group in groups:
        used, response = statistics(group, menu, free)
        if response(0)[0]:
            weights[0, 0] += len(group) * 18
            peaks[0, 0] = 18
            continue
        for s in range(1, 1 << m):
            t = s & used
            valid, amount, longest = response(t)
            if not valid:
                continue
            k = s.bit_count()
            base = 18 + 7 * k + (9 * k).bit_length()
            width = (2 * k - 1).bit_length()
            while t:
                bit = t & -t
                t ^= bit
                if response((s ^ bit) & used)[0]:
                    continue
                weights[s, bit] += base * len(group) + width * amount
                peaks[s, bit] = max(peaks[s, bit], base + width * longest)
    return weights, peaks


def replay(menu, S, W, H):
    a = 0
    total = W[0, 0]
    peak = H[0, 0]
    for v in S:
        b = 1 << menu.index(v)
        a |= b
        total += W[a, b]
        peak = max(peak, H[a, b])
    return total, peak


def threshold(menu, W, H, cap):
    # Minimize just the total with a fixed global cap.
    unreachable = 10**9
    f = [W[0, 0]]
    for s in range(1, 1 << len(menu)):
        todo = s
        low = unreachable
        while todo:
            b = todo & -todo
            todo ^= b
            if H[s, b] <= cap:
                low = min(low, f[s ^ b] + W[s, b])
        f.append(low)
    return f[-1]


class Prices(TestCase):
    @classmethod
    def setUpClass(cls):
        cls.report = json.loads((ARCHIVE / "motionsummary.json").read_text())
        cls.groups = classes()

    def test_pairs_versus_triples(self):
        for free in (False, True):
            needs = set()
            for group in self.groups:
                used, response = statistics(group, range(1, 55), free)
                self.assertTrue(response(used)[0])
                compulsory = frozenset(
                    i + 1
                    for i in range(54)
                    if used >> i & 1 and not response(used ^ (1 << i))[0]
                )
                if compulsory:
                    needs.add(compulsory)
            key = "free" if free else "based"
            cert = self.report[key]["private"]
            self.assertEqual(len(needs), cert["demands"])
            encoded = [[1 << (i - 1) for i in demand] for demand in needs]
            replayed = lower(encoded, 12, 4, save=True)
            self.assertEqual(json.loads(json.dumps(replayed)), cert)
            pairs = {frozenset(t) for U in needs for t in combinations(U, 2)}
            origins = [{1, 28, 37}, {10, 19, 46}]
            self.assertTrue(all(frozenset(t) in needs for t in origins))
            counts = Counter()
            unique = set()
            for B in cert["pair_completions"]:
                self.assertTrue(all(len(set(u)) == 12 for u in B))
                unique.add(tuple(sorted(tuple(u) for u in B)))
                sets = list(map(set, B))
                self.assertTrue(all(any(t <= u for u in sets) for t in pairs))
                counts[tuple(any(t <= u for u in sets) for t in origins)] += 1
            self.assertEqual(len(unique), 20)
            self.assertEqual(
                counts, {(False, False): 8, (True, False): 6, (False, True): 6}
            )

    def test_origin_witnesses(self):
        points = [p for p, *_ in cells(3)]
        for w, sites in [((1, 3, 6), {1, 28, 37}), ((1, 6, 3), {10, 19, 46})]:
            circuits = [w[t:] + w[:t] for t in range(3)]
            by_site = {}
            for u in circuits:
                centroid = tuple(
                    map(sum, zip(*(a for a, _ in spatial(u)), strict=True))
                )
                by_site[points.index(centroid) + 1] = u
            self.assertEqual(set(by_site), sites)
            for gone in sites:
                fixed, other = (u for j, u in by_site.items() if j != gone)
                u = fixed + other + by_site[gone]
                v = fixed + by_site[gone] + other
                self.assertCountEqual(spatial(u), spatial(v))
                self.assertNotEqual(
                    Counter(zip(u, u[1:] + u[:1], strict=True)),
                    Counter(zip(v, v[1:] + v[:1], strict=True)),
                )
                P = [p for j, p in enumerate(points, 1) if j != gone]
                self.assertEqual(
                    reduce_word(crossings(spatial(u), P)),
                    reduce_word(crossings(spatial(v), P)),
                )

    def test_global_thresholds(self):
        for free in (False, True):
            data = self.report["free" if free else "based"]
            menus = data["menus"]
            groups = [[] for _ in menus]
            for g in self.groups:
                for U, h in zip(menus, groups, strict=True):
                    used, response = statistics(g, U, free)
                    if response(used)[0]:
                        h.append(g)
                        break
                else:
                    self.fail("no sufficient full menu")
            edge = [menu_costs(g, U, free) for g, U in zip(groups, menus, strict=True)]
            prev = None
            for cap, total, orders in data["tariff"]["peak_total_orders"]:
                bills = []
                for U, S, (W, H) in zip(menus, orders, edge, strict=True):
                    self.assertCountEqual(S, U)
                    bills.append(replay(U, S, W, H))
                self.assertEqual(
                    (sum(a for a, b in bills), max(b for a, b in bills)), (total, cap)
                )
                lower = sum(
                    threshold(U, *p, cap - 1) for U, p in zip(menus, edge, strict=True)
                )
                if prev is None:
                    self.assertGreaterEqual(lower, 10**9)
                else:
                    self.assertEqual(lower, prev)
                prev = total
            self.assertEqual(
                sum(threshold(U, *p, 10**6) for U, p in zip(menus, edge, strict=True)),
                prev,
            )
