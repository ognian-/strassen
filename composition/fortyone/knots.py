"""Keep a fixed hidden rotation and one lossy residue test."""

from .common import past


def solve(m):
    rotations = past(34, "knots")["rotations"]
    states = [(i, r) for i in range(2) for r in range(len(rotations))]
    values = [dict(rotations[r][i])["ab"] for i, r in states]

    def overlap(q):
        return sorted(set(q[:5]) & set(q[5:]))

    assert len(states) == 10 and not overlap(values)
    probe = [x % m for x in values]
    if not overlap(probe) or len(set(probe)) <= len(overlap(probe)):
        return
    # Disjoint full output alphabets allow a projection onto class.
    # EARLY stops use raw outputs and a fixed rotation.
    table = []
    for first in sorted(set(values) | {-1}):
        for residue in sorted(set(probe) | {-1}):
            possible = [int(x != residue) + (v != first) for x, v in zip(probe, values)]
            layers = [{tuple(possible): []}]
            log = []
            for n in range(6):
                layer = {}
                stopped = []
                for costs, path in layers[-1].items():
                    classes = {i for (i, r), k in zip(states, costs) if k <= 2}
                    if len(classes) == 1:
                        stopped.append([path, min(classes)])
                    elif classes:
                        for y in sorted(set(values) | {-1}):
                            layer[
                                tuple(
                                    min(3, k + (x != y)) for k, x in zip(costs, values)
                                )
                            ] = path + [y]
                log.append([len(layer), len(stopped), stopped[:1]])
                layers.append(layer)
            assert not layers[-1]
            table.append([first, residue, log])
    return dict(
        word="ab",
        modulus=m,
        values=values,
        residues=probe,
        common=overlap(probe),
        branches=table,
    )


def run(times, inputs):
    from itertools import combinations

    bank = {m: r for m in range(2, 50) if (r := solve(m))}
    costs = {
        m: {
            v: max(
                2 + next(j for j, (more, *_) in enumerate(log) if not more)
                for a, b, log in r["branches"]
                if a == v
            )
            for v in {*r["values"], -1}
        }
        for m, r in bank.items()
    }
    pairs = []
    for a, b in combinations(bank, 2):
        plans = [(v, min((costs[m][v], m) for m in (a, b))) for v in sorted(costs[a])]
        pairs.append(
            [max(z[0] for _, z in plans), sum(z[0] for _, z in plans), a, b, plans]
        )
    return dict(costs=costs, pairs=sorted(pairs))
