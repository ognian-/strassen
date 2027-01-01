"""Reconstruct the physical graph and audit the two tight alphabet obstructions."""

import unittest
from collections import defaultdict
from types import SimpleNamespace

from composition.fiftyfour._lights import Lights
from composition.fiftyfour.sixtyfour import reduce_word
from composition.fiftyseven.rightsets import read
from composition.fiftyseven.rightsets_eml import close
from composition.fiftythree.common import past
from composition.fortysix.compiler import graph, plan
from composition.sixtyone.rightsets_palette import cuts


def physical():
    p = plan(past(45, "third")["cases"][1874][1:])
    _, _, edges, _ = graph(p)
    seed = past(50, "eml")["start"][0]
    seen = set(seed)
    nodes = list(seed)
    E = {}
    for x in nodes:
        E[x] = dict(edges(x))
        for y in E[x].values():
            if y not in seen:
                seen.add(y)
                nodes.append(y)
    assert len(nodes) == 4129 and sum(map(len, E.values())) == 17679
    assert all(not x or t for x, t in E.items())
    H = [[(i, (), x) for i, x in enumerate(seed)]]
    for _ in range(4):
        H.append([(s, (*w, j), y) for s, w, x in H[-1] for j, y in E[x].items()])
    g = SimpleNamespace(base=seed[0] | seed[1])
    g.axes = sorted({j for _, w, _ in H[3] for j in w})
    g.name = dict(zip(g.axes, "abcdefghijklmno", strict=True))
    W = {x: reduce_word(Lights.word(g, x)) for x in nodes}
    return sorted(nodes), E, H, W, seed


class Palette(unittest.TestCase):
    @classmethod
    def setUpClass(cls):
        cls.old = read("rightsets_eml", 60)["options"]
        cls.nodes, cls.E, cls.H, cls.W, cls.seed = physical()
        cls.observed = {x for h in cls.H for _, _, x in h}
        cls.p = read("rightsets_palette", 61)["instances"]

    def quotient(self, C, extra):
        groups = defaultdict(list)
        for t in sorted(self.observed):
            groups[C[self.W[t]]].append(t)
        for i, j in extra:
            groups[j].append(self.nodes[i])
        root, own = close(self.E, list(groups.values()))
        A = {j: root(L[0]) for j, L in groups.items()}
        self.assertEqual(len(set(A.values())), len(A))
        E = {
            x: {k: root(y) for k, y in own.get(x, self.E[x]).items()}
            for x in self.E
            if root(x) == x
        }
        return root, E, A

    def test_paid(self):
        for row, d in zip(self.old, read("rightsets_direct", 61), strict=True):
            self.assertLess(d["physical"]["size"], row["full"]["size"])
            self.assertEqual(d["restored"][1], 129)
            self.assertLessEqual(min(d["sizes"][6:]), min(d["sizes"][:6]))
            c = row["codes"]
            root, _E, A = self.quotient(c, d["pins"])
            by = {x: j for j, x in A.items()}
            sink = min(set(range(512)) - set(A))
            label = {x: by.get(root(x), sink) for x in self.nodes}
            R = d["physical"]
            self.assertEqual(len(set(label.values())), R["size"])
            self.assertEqual(R["sink"], sink)
            self.assertTrue(all(label[x] == c[self.W[x]] for x in self.observed))
            table = {}
            for x, Y in self.E.items():
                for j, y in Y.items():
                    self.assertEqual(
                        table.setdefault((label[x], j), label[y]), label[y]
                    )
            self.assertEqual(len(table), R["entries"])
            self.assertEqual(sum(m[0] for m in R["dates"]), 3740)
            total = 0
            for B, q in zip(self.H[1:], R["dates"], strict=True):
                tally = []
                for s, w, x in B:
                    self.assertEqual(label[self.seed[s]], 0)
                    z = 0
                    bill = 0
                    for j in w:
                        v = table[z, j]
                        bill += (v ^ z).bit_count()
                        z = v
                    self.assertEqual(label[x], z)
                    tally.append(bill)
                self.assertEqual(
                    [len(B), max(tally), sum(tally)], [q[0], q[4][0], q[5][0]]
                )
                total += sum(tally)
            self.assertEqual(total, row["goal"])
            self.assertEqual(len(d["pressure"]), 4)

    def test_counts(self):
        controls = read("rightsets_equations", 60)
        counts = []
        for p, a in zip(controls, self.p, strict=True):
            s = []
            for e, h in enumerate(a["trials"]):
                family = cuts(p, e)
                self.assertEqual(len(family), h["size"])
                self.assertEqual(sum(n for b, n in h["floors"]), len(family))
                self.assertEqual(
                    len(h["closed"]), len(family) - dict(h["floors"]).get(0, 0)
                )
                s.extend([len(family), len(h["closed"])])
                for V, b, L, R in h["closed"]:
                    self.assertIn(V, family)
                    self.assertGreaterEqual(b + len(L), 128)
                    self.assertTrue(b + len(L) > 128 or R[-1][1] == -1)
            counts.append(s)
            self.assertEqual(a["loss_floor"], len(p["drops"]) + 2)
        self.assertEqual(
            counts, [[10, 1, 653, 52], [2, 2, 241, 65], [43, 6, 1662, 192]]
        )

    def legal(self, i, root, E, A):
        labels = set(A.values())
        x = root(self.nodes[i])

        def suffix(t):
            # A common continuation hitting different fixed colors proves
            # incompatibility. If this cheap screen misses, use full closure.
            Q = [(x, t)]
            seen = set(Q)
            for a, b in Q:
                if a != b and a in labels and b in labels:
                    return True
                if len(seen) > 128:
                    break
                for k, u in E[a].items():
                    if k in E[b]:
                        v = E[b][k]
                        if u != v and (u, v) not in seen:
                            seen.add((u, v))
                            Q.append((u, v))
            return False

        Y = []
        for j, t in A.items():
            if suffix(t):
                continue
            r, _ = close(E, [(x, t)])
            if len({r(w) for w in A.values()}) == len(A):
                Y.append(j)
        return sorted(Y)

    def test_nine(self):
        row = self.old[1]
        offers = row["transfer"]["certificate"]["offers"]
        V, b, L = self.p[1]["subset"]
        self.assertEqual((len(V), b, len(L)), (9, 123, 6))
        root, E, A = self.quotient(row["codes"], [offers[i] for i in V])
        self.assertEqual(len(A), b)
        for x in L:
            self.assertEqual(self.legal(x, root, E, A), [])
            j = min(set(range(129)) - set(A))
            A[j] = root(self.nodes[x])
        self.assertEqual(len(A), 129)

    def test_tied(self):
        row = self.old[2]
        offers = row["transfer"]["certificate"]["offers"]
        tight = []
        for V, b, L, R in self.p[2]["trials"][1]["closed"]:
            if b + len(L) != 128:
                continue
            pins = [offers[i] for i in V]
            root, E, A = self.quotient(row["codes"], pins)
            self.assertEqual(len(A), b)

            for x in L:
                self.assertEqual(self.legal(x, root, E, A), [])
                j = min(set(range(128)) - set(A))
                A[j] = root(self.nodes[x])
                pins.append([x, j])
            self.assertEqual(len(A), 128)
            for x, j in R:
                self.assertEqual(self.legal(x, root, E, A), [] if j < 0 else [j])
                if j >= 0:
                    pins.append([x, j])
                    root, E, A = self.quotient(row["codes"], pins)
            tight.append(R)
        self.assertCountEqual(
            tight, [[[2570, 15], [2580, 126], [2437, -1]], [[2570, 33], [2516, -1]]]
        )
