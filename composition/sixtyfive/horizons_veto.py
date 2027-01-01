"""One account, two physical paths and a common channel. Exact finite games."""

from collections import Counter
from itertools import product

from ..sixtyone.horizons import lanes
from ._write import emit


def tester(g):
    """Emit the two-lane test for the assertion x>0 iff g."""
    graph = {}

    def add(source, e0, e1):
        assert e0[1] != e1[1]
        assert source not in graph
        graph[source] = (e0, e1)

    for i in range(2):
        add(f"S{i}", (0, f"C{i}", 0), (1, f"D{i}", 0))
        add(f"C{i}", (0, f"price{i}", 0), (1, f"G{i}", 0))
        add(f"G{i}", (0, f"H{i}", 0), (1, f"out{i}", 0))
        add(f"price{i}", (0, f"hard{i}", 0), (1, f"H{i}", 0))
        add(f"H{i}", (i, "fast0", 0), (i, "slow00", 0))
        add(f"fast{i}", (0, "fast0", -1), (1, "fast1", -1))
        for t in range(2):
            add(f"slow{t}{i}", (0, f"slow{1 - t}0", -t), (1, f"slow{1 - t}1", -t))
        for a, truth in [("hard", g), ("D", 1 - g)]:
            if i:
                add(a + "1", (1, "term0", 0), (1, "term1", 0))
            else:
                p = "fork" if a == "hard" else a + "head"
                add(a + "0", (0, p + "0", truth - 1), (0, p + "1", truth - 1))
            add(a + "head" + str(i), (0, f"{a}loop{i}0", -i), (1, f"{a}loop{i}1", -i))
            if not truth:
                for j in range(2):
                    add(
                        f"{a}loop{i}{j}",
                        (0, f"{a}loop{i}0", -i),
                        (1, f"{a}loop{i}1", -i),
                    )
        add(f"fork{i}", (0, f"hardhead{i}", 0), (1, f"again{i}", 0))
        add(f"again{i}", (i, "hardhead0", 0), (i, "hardhead1", 0))
    graph["entry"] = ((0, "G0", 0), (0, "G1", 0))
    # A branch with one terminal path and one continuing path at the same prefix.
    add("mix0", (0, "term0", 0), (1, "term1", 0))
    add("mix1", (0, "mixnext", 0), (1, "term1", 0))
    add("mixnext", (0, "term0", 0), (1, "term1", 0))
    return graph


def front(graph, positions, action):
    nxt = [[], []]
    for v, z in positions:
        for i, (signal, w, inc) in enumerate(graph.get(v, ())):
            if i != action:
                nxt[signal].append((w, max(-1, z + inc)))
    return tuple(tuple(sorted(c)) for c in nxt if c)


def solve(graph, seeds):
    """Saturate z at -1 on nonincreasing audit subgraphs."""
    todo = list(seeds.values())
    nexts = {}
    counts = Counter()
    while todo:
        h = todo.pop()
        if h in nexts:
            continue
        assert 1 <= len(h) <= 2
        counts[len(h), sum(v in graph for v, z in h)] += 1
        moves = tuple(front(graph, h, a) for a in (-1, 0, 1))
        nexts[h] = moves
        for m in moves:
            todo.extend(x for x in m if x not in nexts)
    safe = {h for h in nexts if len({z >= 0 for v, z in h}) == 1}
    prev = set()
    for _ in range(2):
        now = safe
        while True:
            ok = {
                h
                for h in now
                if any(
                    all(m in (now if i == 0 else prev) for m in moves)
                    for i, moves in enumerate(nexts[h])
                )
            }
            if ok == now:
                break
            now = ok
        if not _:
            spent = ok
        prev = ok
    return {
        k: (0 if h in spent else 1 if h in now else 2) for k, h in seeds.items()
    }, sorted([*k, n] for k, n in counts.items())


def run():
    out = []
    for g, x, y in product(range(2), range(6), [0, 1, 7]):
        graph = tester(g)
        seeds = {
            s: ((s + "0", x), (s + "1", y))
            for s in ["S", "D", "C", "hard", "price", "H", "G", "mix"]
        }
        seeds["single"] = (("G0", x),)
        prices, stat = solve(graph, seeds)
        true = (x > 0) == g
        assert prices == {
            "mix": 0,
            "single": 1,
            "G": 1,
            "H": 1,
            "S": 1,
            "D": int(true),
            "hard": 0 if true else 2,
            "price": 1 if true else 2,
            "C": 1 if true else 2,
        }
        out.append([g, x, y, prices, stat])
    return {
        "states": out,
        "graphs": [tester(g) for g in range(2)],
        "old_lanes": [lanes(n) for n in (2, 9, 21)],
    }


if __name__ == "__main__":
    emit(run)
