"""The absolute equality-distance floor and its operational realization."""

from ..fiftyfour._equal import Library, dist, graph, relations
from ..fiftyfour.common import past


def minimum(shape):
    a = sorted(shape)
    if len(a) < 2 or a[-1] == 1:
        return None
    r = next(x for x in a if x > 1)
    R = r - 1 if a[0] == 1 else a[0] + a[1] - 2
    t = min((x for x in a if x > 1 and x + 1 in a), default=R)
    return (2 * t, t) if t < R else (2 * R, 1)


def family(lib, p, q):
    # Put one short triple immediately after the first fourfold class.
    x = (
        [0] * 4
        + [1] * 3
        + [j for j in range(2, p + q) for _ in range(4 if j <= p else 3)]
    )
    before = relations(x)
    rows = []
    for j in range(4):
        if j:
            x[j - 1], x[3 + j] = x[3 + j], x[j - 1]
        answer = lib.evaluate(x)
        assert all(t[1] for t in answer)
        rows.append(answer)
    assert (relations(x) ^ before).bit_count() == 6
    for i, full in enumerate((1236 + 959, 3485)):
        assert rows[0][i][0] == rows[-1][i][0] == len(x) * lib.base - full
        assert 1 in rows[0][i][1] and 1 not in rows[-1][i][1]
    return [p, q, rows]


def run(times, inputs):
    # Symmetry of all named permutations makes one basepoint sufficient.
    old = []
    for shape, R, V in past(54, "reassign"):
        if len(V) == 1:
            assert minimum(shape) is None
            continue
        graphs = graph(V)
        h = dist(graphs, 0)
        target = min(
            ((t ^ V[0][1]).bit_count(), h[i]) for i, (_, t, _) in enumerate(V) if i
        )
        assert minimum(shape) == target
        old.append([shape, target])
    lib = Library(past(54, "shelves"))
    return {
        "eight": old,
        "families": [family(lib, p, q) for p in range(1, 5) for q in range(1, 5)],
    }
