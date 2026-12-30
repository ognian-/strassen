from itertools import combinations
from unittest import TestCase

from composition.lvii_pilot.gln.routes import check_packing, packing


def price(graph, sources, target):
    """Brute force deletion including origins, preserving target."""
    vertices = sorted(set(graph) - {target})
    for k in range(len(vertices) + 1):
        for delete in combinations(vertices, k):
            reach = set(sources).difference(delete)
            while True:
                more = {v for u in reach for v in graph[u]}.difference(delete, reach)
                if not more:
                    break
                reach.update(more)
            if target not in reach:
                return k
    raise AssertionError("all arcs survived all deletions")


class TestPacking(TestCase):
    def test_graphs(self):
        edges = [(i, j) for i in range(1, 5) for j in range(1, 5) if i != j]
        for mask in range(1 << len(edges)):
            adj = {i: [] for i in range(1, 5)}
            for k, (i, j) in enumerate(edges):
                if mask >> k & 1:
                    adj[i].append(j)
            got = packing(adj, [1, 2], 4)
            self.assertEqual(got["size"], price(adj, [1, 2], 4))

    def test_exchange(self):
        graph = {1: [3, 4], 2: [3], 3: [5], 4: [5], 5: []}
        got = packing(graph, [1, 2], 5)
        self.assertEqual(got["size"], 2)
        self.assertEqual(got["early"], [1, 2])
        self.assertEqual(got["late"], [3, 4])
        with self.assertRaises(AssertionError):
            check_packing(graph, [1, 2], 5, got["paths"], [1, 4])
        with self.assertRaises(AssertionError):
            check_packing(graph, [1, 2], 5, [[1, 3, 5], [2, 3, 5]], [3, 4])
