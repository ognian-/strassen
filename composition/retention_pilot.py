"""Run the Campaign XXVI scope assessment with python -B -m composition.retention_pilot."""

import json
from collections import defaultdict, deque
from functools import reduce
from heapq import heappop, heappush
from itertools import combinations
from operator import and_
from pathlib import Path

from . import knot_pilot, planar_pilot
from .campaign6 import report_json

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts"


def obstructions(histories, contexts):
    """Minimal subsets with no common action for some disclosed context.

    Each context maps history to a bit mask of all acceptable actions.
    Exhaustive over one small block with a common context domain.
    """
    bad = {}
    for size in range(1, len(histories) + 1):
        for group in combinations(sorted(histories), size):
            if any(set(g).issubset(group) for g in bad):
                continue
            failed = [
                c
                for c, row in contexts.items()
                if not reduce(and_, (row[h] for h in group))
            ]
            if failed:
                bad[group] = failed
    return bad


def minimum_panels(bad, probes, erasures=0):
    """Unit-cost fixed readings. Any erased addresses are known to the decoder."""
    clauses = [
        {i for i, f in enumerate(probes) if len({f(h) for h in g}) > 1} for g in bad
    ]
    for size in range(len(probes) + 1):
        solutions = [
            s
            for s in combinations(range(len(probes)), size)
            if all(len(c.intersection(s)) > erasures for c in clauses)
        ]
        if solutions:
            return solutions
    return []


def binary_panels(bad, width, errors):
    """Every bad group must have empty intersection of its possible received words."""
    for size in range(width + 1):
        winners = []
        for panel in combinations(range(width), size):
            mask = sum(1 << i for i in panel)
            flips = [
                sum(1 << i for i in changed)
                for d in range(errors + 1)
                for changed in combinations(panel, d)
            ]
            balls = {h: {(h & mask) ^ e for e in flips} for g in bad for h in g}
            if all(not set.intersection(*(balls[h] for h in g)) for g in bad):
                winners.append(panel)
        if winners:
            return winners
    return []


def repairs():
    cells = json.loads((ARCHIVE / "campaign24/dispatch.json").read_text())["cells"]
    blocks = json.loads((ARCHIVE / "campaign25/fold.json").read_text())["horizon"]["1"][
        "failed"
    ]
    bits = [1 << i for i in range(9)]
    probes = [lambda h, b=b: h & b for b in bits]
    contexts = {
        (e, j): {h: row[h | e] for block in blocks for h in block}
        for e in [0] + bits
        for j, row in enumerate(cells)
    }
    bad = {}
    for g in blocks:
        bad.update(obstructions(g, contexts))
    assert all(len(g) == 3 for g in bad)
    panels = [minimum_panels(bad, probes, k) for k in (0, 1)]
    # Independently replay the chosen information partitions after each possible erasure.
    for k, winners in enumerate(panels):
        for panel in winners:
            for kept in combinations(panel, len(panel) - k):
                mask = sum(bits[i] for i in kept)
                for block in blocks:
                    for row in contexts.values():
                        answers = defaultdict(lambda: -1)
                        for h in block:
                            answers[h & mask] &= row[h]
                        assert all(answers.values())
    one_error = binary_panels(bad, 9, 1)
    for panel in one_error:
        mask = sum(1 << i for i in panel)
        for block in blocks:
            # Inspect every received pattern directly, independent of the minimal groups.
            for received in range(512):
                if received & ~mask:
                    continue
                possible = [
                    h for h in block if ((h ^ received) & mask).bit_count() <= 1
                ]
                assert all(
                    reduce(and_, (row[h] for h in possible), -1)
                    for row in contexts.values()
                )
    return dict(
        blocks=blocks,
        contexts=len(contexts),
        obstructions=[(g, len(bad[g]), bad[g][0]) for g in sorted(bad)],
        panels=panels,
        one_error=one_error,
        two_errors=binary_panels(bad, 9, 2),
    )


def distances(graph, goal):
    result = {goal: 0}
    queue = deque([goal])
    while queue:
        v = queue.popleft()
        for u in graph[v]:
            if u not in result:
                result[u] = result[v] + 1
                queue.append(u)
    return result


def expansions(graph, start, goal, lower):
    """Count all nonstale pops, including goal. Tie order is (f, g, vertex)."""
    best = {start: 0}
    work = [(lower[start], 0, start)]
    count = 0
    while work:
        _, d, u = heappop(work)
        if best[u] != d:
            continue
        count += 1
        if u == goal:
            return d, count
        for v in graph[u]:
            if best.get(v, len(graph)) > d + 1:
                best[v] = d + 1
                heappush(work, (d + 1 + lower[v], d + 1, v))
    raise ValueError("unreachable goal")


def benchmark(rows, pairs):
    graph = [[] for _ in rows]
    for i, j in sorted(pairs):
        graph[i].append(j)
        graph[j].append(i)
    bounds = [max(abs(col[i] - col[j]) for i, j in pairs) for col in zip(*rows)]
    tasks = length = 0
    total = [0, 0, 0]
    for goal, target in enumerate(rows):
        exact = distances(graph, goal)
        h = [[0] * len(rows) for _ in total]
        for v, row in enumerate(rows):
            displacement = [
                (abs(a - b) + d - 1) // d if d else 0
                for a, b, d in zip(row, target, bounds)
            ]
            h[1][v] = displacement[0]
            h[2][v] = max(displacement)
        for lower in h:
            assert lower[goal] == 0
            assert all(abs(lower[i] - lower[j]) <= 1 for i, j in pairs)
        for start, expected in exact.items():
            if start == goal:
                continue
            tasks += 1
            length += expected
            for i, lower in enumerate(h):
                cost, count = expansions(graph, start, goal, lower)
                assert cost == expected
                total[i] += count
    return dict(
        tasks=tasks, distance_sum=length, zero=total[0], first=total[1], all=total[2]
    )


def run():
    rows = planar_pilot.loop_rows(6)
    return dict(
        knots=knot_pilot.run(),
        derivative=planar_pilot.arithmetic(),
        planar=planar_pilot.planar(),
        repairs=repairs(),
        paths={
            name: benchmark(rows, pairs)
            for name, pairs in planar_pilot.edges(6).items()
        },
    )


if __name__ == "__main__":
    print(report_json(run()))
