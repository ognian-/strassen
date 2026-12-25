from collections import Counter
from unittest import TestCase

from composition.fiftyfour._dates import Book, read, shortest
from composition.fiftyfour.common import past
from composition.fiftythree.owners import dates, sources


class Restore(TestCase):
    def setUp(self):
        P, L = sources()
        self.books = [Book(P, F) for F in L]

    def test_graph(self):
        for B in self.books:
            for i, j in [(0, 60), (2, 60), (12, 71), (70, 82), (81, 82)]:
                E = B.table(i, j)
                D, prev = shortest(E)
                self.assertEqual(D[-1, -2], 0)
                for e, (m, c, free, date) in E.items():
                    u, v = e
                    Q = B.P[:]
                    Q[i] = B.P[i] if u == -1 else B.P[j] if u == -2 else B.unused[u][0]
                    Q[j] = (
                        B.P[i]
                        if v == -1
                        else B.P[j]
                        if v == -2
                        else B.unused[v][int(v == u)]
                    )
                    self.assertEqual(read(Q, B.H, B.initial), (c, free, date))
                    if D.get(e):
                        p = prev[e]
                        self.assertEqual(
                            sum(a != b for a, b in zip(p, e, strict=True)), 1
                        )
                        self.assertEqual(D[e], D[p] + 1)
                # Independent breadth bound by incident-edge potentials.
                for k in (0, 1):
                    visits = {}
                    for e in E:
                        value = D.get(e, 10**9)
                        visits.setdefault(e[k], set()).add(value)
                    self.assertTrue(all(max(S) - min(S) <= 1 for S in visits.values()))

    def test_all_counts(self):
        for retained, extra, swaps, older in zip(
            past(54, "stages"),
            past(54, "loan"),
            past(54, "swaptime"),
            past(53, "owners"),
            strict=True,
        ):
            for k, old in enumerate(older["hist"]):
                total = sum(x for q, x in old)
                self.assertEqual(
                    total, sum(x for (tag, d), x in retained["all"] if tag == k)
                )
                more = (
                    len(swaps["swaps"])
                    if k == 2
                    else sum(x for (tag, d), x in extra["all"] if tag == k)
                )
                self.assertEqual(total, more)
            self.assertEqual(
                sum(n for k, n in older["priority"]), sum(n for k, n in retained["73"])
            )

    def test_physical(self):
        for B, verify in zip(self.books, past(54, "swaptime"), strict=True):
            checked = Counter()
            for i, j, L, route, c, cert in verify["swaps"]:
                Q = B.P[:]
                self.assertEqual(bool(cert), L < len(route))
                if cert:
                    self.assertGreaterEqual(cert[0], len(route))
                    self.assertTrue(all(d >= len(route) for d, m in cert[2]))
                peak = 0
                for a, x in route:
                    self.assertNotEqual(Q[a], x)
                    Q[a] = x
                    self.assertEqual(len(set(Q)), 83)
                    covered, first = dates(Q, B.H)
                    self.assertEqual(B.initial & ~covered, 0)
                    self.assertLessEqual(
                        max(t + g.bit_count() for t, g in enumerate(first)), 83
                    )
                    peak = max(peak, sum(max(0, z.bit_count() - 1) for z in first))
                self.assertEqual(c, peak)
                Q[i], Q[j] = Q[j], Q[i]
                self.assertEqual(Q, B.P)
                checked[len(route)] += 1
            self.assertEqual(checked, Counter(dict(verify["hist"])))

    def test_excused(self):
        for d, B in zip(past(54, "ownerpaths"), self.books, strict=True):
            for r, path in [*d["examples"], (None, d["other"])]:
                P = B.P[:]
                for i, x, b, f, t in path:
                    P[i] = x
                    self.assertEqual(read(P, B.H, B.initial), (b, f, t))
                self.assertTrue(f)
            self.assertEqual(
                sum(n for (k, v, c), n in d["counts"] if v > 4),
                112 if d["start"] == 12 else 180,
            )
