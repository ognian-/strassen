"""Keep a fixed hidden rotation and one lossy residue test."""

from .common import past


def run(times, inputs):
    rotations = past(34, "knots")["rotations"]
    states = [(i, r) for i in range(2) for r in range(len(rotations))]
    values = [dict(rotations[r][i])["ab"] for i, r in states]

    def overlap(q):
        return sorted(set(q[:5]) & set(q[5:]))

    assert len(states) == 10 and not overlap(values)
    m, probe = next(
        (m, q)
        for m in range(2, 100)
        if len(set(q := [x % m for x in values])) > 1
        and overlap(q)
        and len(set(q)) > len(overlap(q))
    )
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
