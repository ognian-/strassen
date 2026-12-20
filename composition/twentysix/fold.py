"""One fixed update machine, with no phase bit. Resets refill the counter."""

from itertools import product
from ..twentyfive.fold import graph, cover, distance, BITS, analyze, intersections
from .common import get, XXIV


def machine(opts, groups, h):
    init = {x: i for i, g in enumerate(groups) for x in g}
    transitions = [[init[g[0] | e] for e in BITS] for g in groups]

    def run():
        reached = list(map(set, groups))
        for _ in range(h):
            nxt = [s.copy() for s in reached]
            for i, t in enumerate(reached):
                for b, j in zip(BITS, transitions[i]):
                    nxt[j].update(x | b for x in t)
            reached = nxt
        failed = [i for i, t in enumerate(reached) if not all(intersections(t, opts))]
        return reached, failed

    reached, failed = run()
    collisions = []
    if failed:
        assert len(failed) == 1 and h == 1
        j = failed[0]
        collisions = [j, sorted(reached[j])]
        for i, t in enumerate(groups):
            if len(t) < 2:
                continue
            for b, d in enumerate(transitions[i]):
                if d != j:
                    continue
                for v in range(len(groups)):
                    if all(intersections(reached[v] | {x | BITS[b] for x in t}, opts)):
                        transitions[i][b] = v
                        break
                reached, failed = run()
                if not failed:
                    break
            if not failed:
                break
    assert not failed
    answers = [intersections(t, opts) for t in reached]
    for x, i in init.items():
        targets = [(x, i)]
        for k in range(h + 1):
            assert all(
                all(a & ~r[y] == 0 and a for a, r in zip(answers[v], opts))
                for y, v in targets
            )
            targets = [
                (y | b, j) for y, v in targets for b, j in zip(BITS, transitions[v])
            ]
    return dict(
        groups=groups,
        transitions=transitions,
        reached=list(map(sorted, reached)),
        answers=answers,
        collision=collisions,
    )


def run(times, inputs):
    opts = get("dispatch", XXIV)["cells"]
    old = get("fold")
    counts, ex = distance(opts)
    assert max(counts) == 3 and counts[3] == 103
    assert (
        sum(
            bool(analyze([r])["joint_obstruction"])
            for r in product(range(1, 8), repeat=4)
        )
        == 60
    )
    result = {}
    for k in (1, 2):
        pairs, failed, gs = graph(opts, k)
        items, lower = cover(gs)
        assert lower[0] == len(items) == old["horizon"][str(k)]["widths"][0]
        result[k] = machine(opts, items, k)
    return dict(
        pairs=counts, witness=ex, hidden=result, reset=[len(result[2]["groups"]), 512]
    )
