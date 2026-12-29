"""Joint initial order after assigning a fixed date panel to every loss report."""

from collections import defaultdict
from fractions import Fraction as Q
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from subprocess import run as execute
from tempfile import TemporaryDirectory

from ..fiftyfive._motionmenus import faces
from ..fiftyfour._walkmenus import blockers, ids, mask
from ..fortyseven.common import get, past
from ..liv_pilot.punctures import conjugacy, reduce_word
from . import driftrescue as d
from . import jointorders as j

REQUIRES = ("driftrescue", "jointorders")


def pairs(R, W, I, free, panels):
    classes = defaultdict(list)
    for i, r in enumerate(R):
        classes[r["edge"]].append(i)
    for edges, L in classes.items():
        if len(L) == 1:
            continue
        regions = faces(3, edges)
        addr = [next(ids(f)) for f in regions]
        obs = sorted({R[i]["period"][1] for i in L})
        limits = d.critical(obs[0], obs[-1])
        contrasts = defaultdict(list)
        for t in range(1 << len(addr)):
            absent = sum(x for b, x in enumerate(regions) if not t >> b & 1) & I
            keep = {x for b, x in enumerate(addr) if t >> b & 1}
            hits = {}
            for i in L:
                z = (v for v in W[i] if abs(v) in keep)
                hits[i] = conjugacy(z) if free else reduce_word(z)
            for x, y in combinations(L, 2):
                if free and R[x]["free"] == R[y]["free"]:
                    continue
                if hits[x] == hits[y]:
                    contrasts[x, y].append(absent)
        if not contrasts:
            continue
        rows = []
        for (x, y), F in contrasts.items():
            B = d.date_mask(R[x]["word"]) ^ d.date_mask(R[y]["word"])
            rows.append((B, R[x]["period"][1] != R[y]["period"][1], d.minimize(F)))
        index = next(
            k
            for k, U in enumerate(panels)
            if all(mask(U) & a for m, c, F in rows for a in F)
        )
        yield index, [W[i] for i in L], limits, rows


def protocol(C, U, I, axis, t, free):
    missed = defaultdict(set)
    lag_volume = 0
    use = []
    for k, W, limits, rows in C:
        lag = t < limits[axis]
        if lag:
            lag_volume += len(W)
        items = [(m, F) for m, changes, F in rows if not lag or not changes]
        use.append((k, W, items))
        for m, F in items:
            for a in F:
                hit = mask(U[k]) & a
                assert hit
                if hit.bit_count() == 1:
                    missed[hit].add(m)
    lists = {1 << (v - 1): d.solve(missed[1 << (v - 1)]) for v in ids(I)}
    G = [[] for _ in U]
    for k, W, items in use:
        need = d.minimize(
            a & ~cell
            for m, F in items
            for cell, (cost, ways, questions) in lists.items()
            if not questions & m
            for a in F
        )
        if not need:
            continue
        assert all(mask(U[k]) & a for a in need)
        late = min(
            (*j.bill(W, z, free), z) for z in blockers(need) if z.bit_count() <= 12
        )
        G[k].append((W, need, late))
    return G, lists, lag_volume


def rate(U, G, free, binary, lag_volume, raw):
    lines = iter(raw.splitlines())
    parts = []
    for panel, rows in zip(U, G, strict=True):
        labels = []
        for _ in range(int(next(lines))):
            a, b, *order = map(int, next(lines).split())
            labels.append((a, b, [panel[i] for i in order]))
        H = j.hull(labels)
        direct, _ = j.direct(panel, rows, free, [w for t, a, b, w in H])
        assert [(t, a, b) for t, a, b, w in direct] == [(t, a, b) for t, a, b, w in H]
        parts.append(H)
    assert next(lines, None) is None
    basic = (11 + 2 + 5 + 5 + binary) * 1680 + lag_volume
    volume = sum(len(W) for rows in G for W, q, v in rows)
    late = basic - 2 * 1680 + sum(g for rows in G for W, q, (g, p, z) in rows)
    result = []
    for t in sorted({a for H in parts for a, *_ in H}):
        rows = [j.piece(H, t) for H in parts]
        result.append(
            (
                t,
                basic + sum(a for u, a, b, w in rows),
                sum(b for u, a, b, w in rows),
                [w for u, a, b, w in rows],
            )
        )
    assert result[-1][2] == 0
    fixed = result[-1][1]
    lower = min(
        (Q(a - late, volume - b) for t, a, b, w in result if b < volume), default=None
    )
    upper = max((Q(fixed - a, b) for t, a, b, w in result if b), default=None)
    return {
        "messages": basic,
        "site_volume": volume,
        "late": late,
        "fixed": fixed,
        "joint": result,
        "activation": [lower, upper],
        "examples": [
            [p, j.value(result, Q(p)), late + volume * p] for p in (0, 16, 24, 48, 96)
        ],
    }


def run(times, inputs):
    controls = get("driftrescue", inputs)
    R, I, W = j.data()
    result = {}
    with TemporaryDirectory() as h:
        f = Path(h) / "orders"
        source = Path(__file__).with_name("_jointorders.cpp")
        execute(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                "-Wextra",
                "-Werror",
                str(source),
                "-o",
                str(f),
            ],
            check=True,
        )
        for mode in ("based", "free"):
            free = mode == "free"
            U = past(55, "motionsummary")[mode]["menus"]
            C = list(pairs(R, W, I, free, U))
            results = []
            for key, axis in [("best", 1), ("imaginary", 0)]:
                for rec in controls[key][mode]:
                    t = Q(rec["tan2"])
                    G, L, volume = protocol(C, U, I, axis, t, free)
                    binary = max(k for k, n, b in L.values())
                    lo = max(k for h, k, n, b in rec["reported"])
                    assert binary >= lo
                    data = {
                        "axis": key,
                        "tan2": t,
                        "hits": volume,
                        "broad": lo,
                        "binary": binary,
                        "dates": [[x, *L[1 << (x - 1)]] for x in ids(I)],
                    }
                    raw = check_output([str(f)], input=j.feed(U, G, free), text=True)
                    data.update(rate(U, G, free, binary, volume, raw))
                    results.append(data)
            result[mode] = results
    return result
