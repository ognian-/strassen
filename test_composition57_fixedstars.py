from itertools import combinations, product
from unittest import TestCase

from composition.fiftyseven._ratios import menu, words
from composition.fortyseven.common import past


def assert_decidable(t, ports, full=False):
    p = t["vertex"]
    ans = {}
    for tail in product(range(1, p), repeat=len(ports) - 1):
        W = dict(zip(ports, (1, *tail), strict=True))
        c = [(W[i] - W[j] == 0, W[i] + W[j] == p) for i, j in combinations(ports, 2)]
        c += [W[i] * r % p == W[j] for i, j, r, _ in t["probes"] if i in W and j in W]
        target = tail if full else sum(W.values()) % p == 0
        if ans.setdefault(tuple(c), target) != target:
            return False
    return True


class ClaimedPrices(TestCase):
    def test_fixed(self):
        for t in past(57, "fixedstars"):
            d = t["degree"]
            self.assertEqual(t["cycles"], sum(g[-1] for g in t["probes"]))
            for r in range(2 if t["installed"] else d, d + 1):
                for P in combinations(range(d), r):
                    self.assertTrue(assert_decidable(t, P))
            # Every paid comparison in a minimum fixed panel is essential.
            for off in t["probes"]:
                z = t.copy()
                z["probes"] = [x for x in t["probes"] if x != off]
                self.assertTrue(
                    any(
                        not assert_decidable(z, P)
                        for r in range(3 if t["installed"] else d, d + 1)
                        for P in combinations(range(d), r)
                    )
                )

    def test_odd_removal(self):
        for t in past(57, "onehole"):
            self.assertTrue(assert_decidable(t, range(4)))
            for h in range(4):
                self.assertEqual(
                    assert_decidable(t, [j for j in range(4) if j != h]),
                    h != t["exception"],
                )

    def test_adaptive(self):
        for t in past(57, "choosestar"):
            p, d = t["vertex"], t["degree"]
            Q = menu(p, d)
            B = words(p, d, Q, tuple(range(d)))
            active = {tuple(r[0]): r for r in t["active_blocks"]}
            for key, block in B.items():
                if key not in active:
                    self.assertEqual(len({j[-1] for j in block}), 1)
                    continue
                W = active[key]
                it = iter(W[-1])

                def decode():
                    x = next(it)
                    if x < 0:
                        return -1 - x
                    return (x, decode(), decode())

                tree = decode()
                self.assertIsNone(next(it, None))
                paid = []
                for _, mask, y in block:
                    node = tree
                    price = 0
                    while isinstance(node, tuple):
                        x = node[0]
                        price += Q[x][3]
                        node = node[1 + ((mask >> x) & 1)]
                    self.assertEqual(node, y)
                    paid.append(price)
                self.assertEqual(max(paid), W[3])

    def test_full_recovery(self):
        z = past(57, "recoverstar")
        self.assertEqual(z["installed_totals"][:3], [36, 41, 50])
        self.assertEqual(z["adaptive"], 14)
        for t in z["recovery"]:
            self.assertTrue(assert_decidable(t, range(4), True))
