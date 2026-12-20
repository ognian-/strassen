"""Common integral maps for every compatible subset of six labelled charts."""

from collections import Counter
from itertools import product
from random import Random
from time import perf_counter
from ..twentyfour import recovery as old
from ..twentyfour.recovery import H, zero, evalrow, weight, ROWS


def choices(mask):
    return [i for i in range(6) if mask >> i & 1]


def widths(mask):
    # Both orientations act on the two halves of the distinguished tile.
    return tuple(
        max([0] + [5 + (i % 2) for i in choices(mask) if i // 2 in (side, 2)])
        for side in range(2)
    )


def canonical(mask):
    return tuple(sorted(widths(mask), reverse=True))


def words(shape):
    return [(x, y, z) for x in range(4) for y in range(3) for z in range(shape[x // 2])]


def prices(shape):
    first = 4 if shape[1] else 2
    cap = first + shape[0] + 1
    n = 6 * sum(shape)
    return [[n, (n + cap - 1) // cap, 2, 1], [n, 2, 2, 1]]


def data(shape):
    base, m, c = old.table((4, 3, 6))
    v = words(shape)
    pos = [base.index(q) for q in v]
    outside = sorted(set(range(72)) - set(pos))
    # Every excluded Newton row vanishes on the retained points.
    assert not any(m[j][i] for j in outside for i in pos)
    return (
        v,
        [[m[i][j] for j in pos] for i in pos],
        {h: [r[i] for i in pos] for h, r in c.items()},
    )


def colours(v, b, s, values, cost):
    if b in (0, 3) or len(v) != 66:
        return old.colours(v, b, s, values, cost)
    rows = [i for i, d in enumerate(cost[zero]) if d <= b]
    columns = [[values[i][j] for i in rows] for j in range(len(v))]
    visit = list(range(len(v)))
    random = Random(25012)
    for it in range(1, 4001):
        random.shuffle(visit)
        result = old.colour([columns[j] for j in visit], s)["colours"]
        assignment = [result[visit.index(j)] for j in range(len(v))]
        if all(
            old.inverse(values, rows, [j for j, k in enumerate(assignment) if k == t])
            for t in range(s)
        ):
            return assignment, it
    raise ArithmeticError(("integral colours", len(v), b))


def compile_block(shape):
    v, m, c = data(shape)
    for h in H:
        assert c[h] == [sum(weight(ROWS[a][u[a]], h[a]) for a in (0, 2, 1)) for u in v]
    for i, u in enumerate(v):
        for j, q in enumerate(v):
            a, b, d = [evalrow(ROWS[k][u[k]], ROWS[k][q[k]]) for k in range(3)]
            assert a * (b * d) == (a * d) * b == m[i][j]
    out = []
    for b in range(4):
        cap = sum(d <= b for d in c[zero])
        s = (len(v) + cap - 1) // cap
        choice, it = colours(v, b, s, m, c)
        slots = [
            (j, h, h, tuple(i for i, t in enumerate(choice) if t == j))
            for j in range(s)
            for h in H
        ]
        result = old.verify(v, m, c, slots, b, True)
        assert result["wire"] == s
        out.append([cap, it, result])
    levels, it = old.first_level(v, m, c)
    fused = old.verify(v, m, c, old.fused(v, levels), 1, False)
    sep, low = prices(shape)
    assert [r[2]["wire"] for r in out] == sep
    assert fused["wire"] == low[1] == 2
    return dict(
        shape=shape,
        words=v,
        hist=[c[zero].count(j) for j in range(4)],
        prices=[sep, low],
        separate=out,
        fused=fused,
        trials=it,
    )


def first_axis():
    # Per-tile reflection on the first coordinate also works at odd slots.
    raw = old.keys((6, 6))
    inv = old.old.w.transform(6, 2)
    checks = 0
    for a, b in product((1, 3, 5), repeat=2):
        for flip in range(2):
            for i, j in ROWS[0]:

                def point(x, y):
                    return ((a + 1 - x if flip else x - a), y - b)

                values = [u**i * v**j for x, y in raw for u, v in [point(x + 1, y + 1)]]
                coeff = [sum(v * w for v, w in zip(row, values)) for row in inv]
                assert all(
                    not c or (p <= i and q <= j) for (p, q), c in zip(raw, coeff)
                )
                for u, v in ROWS[0]:
                    x, y = a + u, b + v
                    assert sum(
                        z * evalrow(t, (x - 1, y - 1)) for t, z in zip(raw, coeff)
                    ) == evalrow((i, j), point(x, y))
                    checks += 1
    return checks


def inclusion(charts, mask):
    # A local coordinate depends only on the physical address and letter.
    # The outer loop knows the subset but the individual chart is hidden.
    ids = choices(mask)
    shape = canonical(mask)
    flip = int(widths(mask) != shape)
    axes = []
    for axis in range(3):
        lookup = []
        for j in range(len(charts[0][3][axis])):
            merged = set().union(*(charts[i][3][axis][j] for i in ids))
            if axis == 0:
                a, b = 1 + 2 * (j // 6), 1 + 2 * ((j // 2) % 3)
                local = {
                    u: 2 * ((u[0] - a) ^ flip ^ (j % 2)) + u[1] - b for u in merged
                }
            else:
                full = max((charts[i][3][axis][j] for i in ids), key=len)
                assert merged == set(full)
                local = {u: k for k, u in enumerate(full)}
            assert len(local) == len(set(local.values()))
            lookup.append(local)
        axes.append(lookup)
    host = {v: i for i, v in enumerate(words(shape))}
    # Encode each restriction as a bit mask on the canonical ideal.
    # Every pair of records in the same slot uses the same lookup.
    spectrum = Counter()
    counts = Counter()
    first = 0
    seen = {}
    for address in product(*(range(len(r)) for r in axes)):
        requests = 0
        for i in ids:
            groups = charts[i][3]
            key = tuple(
                tuple(r[j][u] for u in group[j])
                for r, group, j in zip(axes, groups, address)
            )
            if key not in seen:
                seen[key] = sum(1 << host[v] for v in product(*key))
            at = seen[key]
            counts[i] += at.bit_count()
            requests |= at
        if address == (0, 0, 0):
            first = requests
        spectrum[requests] += 1
    assert first == (1 << len(host)) - 1
    assert all(counts[i] == 36**3 for i in ids)
    return dict(
        mask=mask,
        shape=shape,
        flip=flip,
        addresses=[list(z) for z in sorted(spectrum.items())],
        records=sum(counts.values()),
    )


def run(times, inputs):
    panel = old.charts()
    blocks = []
    for shape in sorted(set(map(canonical, range(1, 64)))):
        t = perf_counter()
        blocks.append(compile_block(shape))
        times[str(shape)] = perf_counter() - t
    t = perf_counter()
    maps = [inclusion(panel, j) for j in range(1, 64)]
    times["inclusions"] = perf_counter() - t
    return dict(
        charts=panel,
        blocks=blocks,
        compatible=maps,
        reflections=first_axis(),
        translations=[old.old.chart_checks(n)[1] for n in (3, 5, 6)],
    )
