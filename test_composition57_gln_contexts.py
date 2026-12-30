from collections import Counter
from itertools import product
from random import Random
from unittest import TestCase

from composition.lvii_pilot.gln.client import contexts as co


def direct(edges, root, stop):
    visited = set()
    todo = [root]
    while todo:
        i = todo.pop()
        if i not in visited:
            visited.add(i)
            if i not in stop:
                todo.extend(edges[i])
    return visited


def protected(graph, anchors, roots):
    outer = {k: 0 for k in graph}
    for b, x in enumerate(roots):
        for y in direct(graph, x, set(anchors)):
            outer[y] |= 1 << b
    for b, x in enumerate(anchors):
        reach = {x}
        for z in graph[x]:
            reach |= direct(graph, z, set(anchors))
        for y in reach:
            outer[y] |= 1 << (co.SHIFT + b)
    return {k: ("thm", v, v, v) for k, v in outer.items()}


def validate(test, original, after, anchors, roots):
    left = protected(original, anchors, roots)
    right = protected(after, anchors, ())
    table = co.incidence(left, right, 1)
    for subset in range(1 << len(anchors)):
        changed = {k for i, k in enumerate(anchors) if subset & (1 << i)}
        graph = {x: after[x] if x in changed else original[x] for x in original}
        truth = Counter()
        for i, k in enumerate(roots):
            for x in direct(graph, k, set()):
                truth[x] |= 1 << i
        basis = co.evaluate(table, subset, anchors)
        test.assertEqual(
            {k: co.sources(row, basis, subset) for k, row in table.items()},
            {k: truth[k] for k in graph},
        )


class ConditionalGraphTests(TestCase):
    def test_reachable_and_unreachable_cycles(self):
        for pair in product(range(8), repeat=3):
            edges = {
                i: {j for j in range(3) if v & (1 << j)} for i, v in enumerate(pair)
            }
            variant = {0: edges[0], 1: {2}, 2: {1}}
            validate(self, edges, variant, [1, 2], [0])

    def test_all_32_calls(self):
        rng = Random(2359)

        def row():
            return {i for i in range(11) if rng.random() < 0.14}

        for _ in range(31):
            edges = {i: row() for i in range(11)}
            anchors = [1, 3, 7, 8, 9]
            variant = {**edges, **{i: row() for i in anchors}}
            validate(self, edges, variant, anchors, [0, 3, 4, 10])

    def test_parse(self):
        bit = 1 << co.SHIFT
        lines = [
            "D\t9\tthm\tF",
            "P\t9",
            f"W\tF\tthm\t{bit + 1}\t{bit + 1}\t{bit + 1}",
            f"W\tG\tdef\t0\t0\t{bit}",
            "H\t0\t0\t8",
            "H\t1\t0\t8",
            "H\t2\t0\t8",
        ]
        calls, locus, hist = co.read_tables(lines)
        self.assertEqual(calls, ["F"])
        self.assertEqual(locus["G"][3], bit)
        self.assertEqual(hist, [Counter({0: 8})] * 3)
        with self.assertRaises(AssertionError):
            co.read_tables(lines + [lines[-1]])
        with self.assertRaises(AssertionError):
            co.read_tables(lines + [f"W\tH\tdef\t{bit}\t0\t{bit}"])

    def test_union(self):
        diff = Counter({(1, 2): 4, (3, 1): 1, (0, 1): 7, (2, 0): 3})
        self.assertEqual(
            co.delta(diff, 3), {"before": 8, "dropped": 3, "added": 7, "after": 12}
        )
        self.assertEqual(
            co.delta(diff, 1), {"before": 5, "dropped": 4, "added": 7, "after": 8}
        )
