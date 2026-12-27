"""Campaign LIV. Public labels, the power clock, and lost winding sites."""

from collections import Counter, defaultdict
from itertools import combinations, combinations_with_replacement, pairwise
from math import gcd
from typing import NamedTuple

from ..liv_pilot.flows import (
    PROBES_64,
    O,
    area2,
    chart,
    cyclic,
    lags,
    minus,
    observed_winds,
    point,
    quadrant,
    radius,
    rotate,
    velocities,
)
from ._tripleprobe_geometry import perturbation, read, supports, verify
from ._tripleprobe_timing import price


class Row(NamedTuple):
    public: tuple
    path: tuple
    field: tuple
    full: tuple
    period: tuple
    edges: tuple
    five: tuple
    controls: tuple


def paths(a, b, c):
    t = a, b, c
    yield "absolute", tuple(minus(point(i), point(a)) for i in t)
    yield "first", chart(t, (0, 0))
    yield "previous", chart(t)
    yield "inherited", chart(t, inherit=True)
    yield "line", (O, (b - a, 0), (c - a, 0))


def direction(v):
    x, y = v
    g = gcd(x, y) or 1
    return x // g, y // g


def mark(mode, u, end):
    """One predetermined bit of the first step, using the public endpoint where known."""
    x, y = u
    if mode == "previous":
        return int(x + y < 0 or (x + y == 0 and x > 0))
    if mode == "inherited":
        return int(rotate(u, -quadrant(u))[1] > 0)
    if mode not in ("absolute", "first", "line"):
        raise ValueError(mode)
    a, b = end
    return int(2 * (a * x + b * y) > a * a + b * b)


def census():
    modes = defaultdict(dict)
    for a, b, c in combinations_with_replacement(range(1, 33), 3):
        d, e = b - a, c - b
        public = a, c, radius(point(1 + d)), radius(point(1 + e))
        for mode, path in paths(a, b, c):
            u, v = velocities(path)
            power = lags((u, v))
            assert power[1][1] == area2(path)
            field = path if area2(path) else ()
            edges = tuple(sorted(pairwise(path)))
            controls = (
                u,
                int((u[0] or u[1]) > 0),
                (direction(u), direction(v)),
                int(d > e),
                mark(mode, u, path[-1]),
            )
            five = observed_winds(path)
            assert five == tuple(read(field, (*p, 64)) for p in PROBES_64)
            modes[mode][a, b, c] = Row(
                public, path, field, power, cyclic(power), edges, five, controls
            )
    return modes


def split(rows, key):
    pieces = defaultdict(list)
    for r in rows:
        pieces[key(r)].append(r)
    return list(pieces.values())


def profile(groups):
    counts = Counter(map(len, groups))
    return {
        "classes": len(groups),
        "sizes": [[s, counts[s]] for s in sorted(counts)],
        "pairs": sum(n * s * (s - 1) // 2 for s, n in counts.items()),
        "index_bits": sum(n * s * (s - 1).bit_length() for s, n in counts.items()),
    }


def info(groups, key):
    """Fixed-width name for a symbol within each known fibre."""
    peak = total = 0
    for g in groups:
        n = len({key(r) for r in g})
        width = (n - 1).bit_length()
        peak = max(peak, width)
        total += width * len(g)
    return [peak, total]


def controls(groups):
    out = []
    ambiguous = [g for g in groups if len(g) > 1]
    for j in range(len(groups[0][0].controls)):
        widths = []
        extra = pairs = lost = 0
        for g in ambiguous:
            pieces = split(g, lambda r, j=j: r.controls[j])
            widths.append(((len(pieces) - 1).bit_length(), len(g)))
            extra += len(pieces) - 1
            for block in pieces:
                pairs += len(block) * (len(block) - 1) // 2
                lost += sum(a.five != b.five for a, b in combinations(block, 2))
        out.append(
            [
                len(groups) + extra,
                pairs,
                lost,
                max((w for w, n in widths), default=0),
                sum(w * n for w, n in widths),
            ]
        )
    assert out[0][1] == 0
    return out


def timing(public, given, side, offset, observation=None):
    def blocks(groups):
        for g in groups:
            if len(g) < 2:
                continue
            if observation is None:
                values = tuple(r.field for r in g)
                installed = None
            else:
                values = installed = tuple(observation(r) for r in g)
            yield tuple(map(side, g)), values, installed

    return {
        "before": price(blocks(public), offset),
        "after": price(blocks(given), offset),
    }


def panel(mode, rows, public, lines, key):
    data = list(rows.values())

    def side(r):
        return getattr(r, key)

    given = split(data, lambda r: (r.public, side(r)))
    offset = perturbation(lines)
    obligations = [
        (a.field, b.field)
        for g in given
        for a, b in combinations(g, 2)
        if a.field != b.field
    ]
    field = split(data, lambda r: (r.public, side(r), r.field))
    assert all(len({r.controls[-1] for r in g}) == len(g) for g in field)
    if key == "full" and mode in ("absolute", "first", "line"):
        assert all(len({r.controls[-1] for r in g}) == len(g) for g in given)
    if mode == "absolute":
        assert all(
            (u.field == v.field) == (u.controls[2] == v.controls[2])
            for g in given
            for u, v in combinations(g, 2)
        )
    report = {
        "base": profile(given),
        "side_bits": info(public, side),
        "base_controls": controls(given),
        "field": profile(field),
        "field_mark_bits": info(field, lambda r: r.controls[-1]),
        "field_timing": timing(public, given, side, offset),
        "installation": verify(mode, key, rows, obligations, lines),
    }
    assert report["base"]["pairs"] - report["field"]["pairs"] == len(obligations)
    probes = []
    for loss in range(6):

        def available(r, loss=loss):
            return r.five if not loss else r.five[: loss - 1] + r.five[loss:]

        before = split(data, lambda r: (r.public, available(r)))
        after = split(data, lambda r: (r.public, side(r), available(r)))
        probes.append(
            {
                **profile(after),
                "side_bits_after_probes": info(before, side),
                "controls": controls(after),
                "timing": timing(public, given, side, offset, available),
            }
        )
    report["pilot"] = probes
    return report


def run(times, inputs):
    result = {}
    for mode, rows in census().items():
        public = split(rows.values(), lambda r: r.public)
        assert len(rows) == 5984 and len(public) == 2022
        lines = supports(r.path for r in rows.values())
        result[mode] = {
            key: panel(mode, rows, public, lines, key)
            for key in ("full", "period", "edges")
        }
        assert result[mode]["edges"]["base"]["classes"] == 5984
        assert result[mode]["period"]["field"] == result[mode]["full"]["field"]
    return {
        "probes_times_64": PROBES_64,
        "public": profile(public),
        "controls": [
            "first_move",
            "sign",
            "ordered_directions",
            "first_gap_larger",
            "chart_mark",
        ],
        "control_columns": [
            "classes",
            "pairs",
            "intact_pairs_still_lost",
            "max_bits",
            "sum_bits",
        ],
        "pilot_indices": ["all", "lose_1", "lose_2", "lose_3", "lose_4", "lose_5"],
        "price_columns": ["active_contexts", "max_menu", "peak", "sum"],
        "price_objectives": [
            "fixed_reads",
            "adaptive_reads",
            "prefix_bits",
            "prefix_with_addresses",
        ],
        "charts": result,
    }
