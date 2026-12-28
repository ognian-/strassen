"""Independent enumeration of an interacting profile and actual mixed prices."""

import json
from itertools import product
from math import comb
from pathlib import Path
from unittest import TestCase

from composition.fiftyfive.inbank import record, tree
from composition.fiftyfour._pages import children
from composition.fiftysix import mixbank as M

R = json.loads(
    (Path(__file__).parent / "artifacts/campaign56/mixbank.json").read_text()
)


def cost(W, P, hints):
    def visits(k, u):
        if k[:2] in P:
            return 1
        Y = list(children(*k))
        if u and len(Y) == 2:
            return 1 + visits(Y[int(u[0])], u[1:])
        return 1 + sum(visits(child, u) for child in Y)

    total = sum(comb(*p) for p in P)
    for k, item in zip(W, hints):
        if item is None:
            total += W[k] * visits(k, "")
        else:
            c = item[2]
            total += tree(k)[0] + W[k] * (visits(k, bin(c)[3:]) if c else 1)
    return total


def all_pages(pages, width, i, room):
    yield (), room
    for j in range(i, len(pages)):
        if width[j] <= room:
            for z, k in all_pages(pages, width, j + 1, room - width[j]):
                yield (pages[j], *z), k


class TestBank(TestCase):
    def test_micro(self):
        W = {(5, 3, 22): 7, (6, 4, 17): 9}
        data = M.build(W, 88)
        for B, kind in product((48, 64, 88), ("pages", "fork", "mixed")):
            options = []
            for k, q in W.items():
                z = record(k, q) if kind != "pages" else []
                options.append([None, *[a for a in z if kind == "mixed" or a[2]]])
            installed = []
            for h in product(*options):
                d = sum(item[0] * 8 for item in h if item)
                if d <= B:
                    for p, _ in all_pages(*data[:2], 0, B - d):
                        installed.append(cost(W, p, h))
            score, p, r, _, _ = M.optimize(data, B, kind)
            self.assertEqual(M.price(W, p, r)[-1], min(installed))
            self.assertEqual(
                score, sum(q * tree(k)[0] for k, q in W.items()) - min(installed)
            )

    def test_mixed(self):
        self.assertEqual(R["counts"][0][:2], [57344, 6103])
        self.assertEqual(R["counts"][1][:2], [20321, 2756])
        self.assertEqual(R["base"], [2217629, 417769, 367972])
        selected = {(p["train"], p["cap"], p["menu"]): p for p in R["policies"]}
        for j, c in product(range(3), M.CAPS):
            a, b, d = [
                selected[j, c, name]["bills"][0][-1]
                for name in ("pages", "fork", "mixed")
            ]
            self.assertGreaterEqual(a, b)
            self.assertGreaterEqual(b, d)
        p = selected[2, 1488, "mixed"]
        self.assertTrue(p["pages"])
        self.assertEqual(len([v for v in p["marked"] if v[3]]), 3)
        self.assertLess(p["bills"][0][-1], selected[2, 1488, "pages"]["bills"][0][-1])

    def test_consumed_forks(self):
        trial = next(
            p
            for p in R["policies"]
            if p["train"] == 2 and p["cap"] == 1488 and p["menu"] == "mixed"
        )
        self.assertEqual(trial["bills"][0], [130, 234325, 129, 129, 234455])
        endings = {}
        for n, s, r, code, d in trial["marked"]:
            self.assertEqual((n, s, code, d), (8, 5, 63, 5))
            u = r
            used = 0
            while [n, s] not in trial["pages"]:
                if (u - (1 << (n - 1))) % 3 == 0:
                    used += n > s
                    u = ((u - (1 << (n - 1))) // 3) % 3 ** (s - 1)
                    s -= 1
                n -= 1
            endings[r] = (n, s, u, used)
        self.assertEqual(
            endings, {149: (5, 2, 1, 3), 176: (5, 2, 2, 3), 179: (5, 3, 22, 2)}
        )
