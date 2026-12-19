"""Delete whole components of each legal route graph. Rebase after every deletion."""

import json
from itertools import combinations
from time import perf_counter

from ..eleven import digits as xi
from .union import charts


def routes(n, graph):
    # Every square pairs x with n+z-x. Different squares at z are disjoint.
    names = []
    for z, faces in sorted(graph.items()):
        vertices = {v for e in faces for v in e}
        if len(vertices) != 2 * len(faces):
            raise ArithmeticError("component")
        for a, b in sorted(faces):
            if a + b != n + z or xi.carry(n, a, z) != xi.carry(n, b, z):
                raise ArithmeticError("pair")
            if len(faces) > 1:
                names.append((z, a, b))
    return names


def rebase(n, names, deleted):
    groups = {}
    for i, (z, a, b) in enumerate(names):
        if i not in deleted:
            groups.setdefault(z, []).append(a)
    return [[n, a, z, g[0], n] for z, g in groups.items() for a in g[1:]]


def columns(loops):
    return [
        tuple(i - j for i, j in zip(xi.carry(n, a, z), xi.carry(n, b, z)))
        for n, a, z, b, _ in loops
    ]


def compare(n, names, deleted, tiles):
    loops = rebase(n, names, deleted)
    v = columns(loops)
    d = xi.x.smith([r for r in zip(*v) if any(r)])
    r = dict(loops=loops, rank=len(d), smith=d)
    if len(loops) - len(d) < 14:
        raise ArithmeticError("control")
    return [
        xi.marking(r, label, key, tiles)
        for label, key in (
            ("near", lambda n, a, z, b: (abs(z - n), z, a, b)),
            ("far", lambda n, a, z, b: (-abs(z - n), z, a, b)),
        )
    ]


def run(times, inputs):
    graphs = xi.x.extract(json.loads((xi.x.NINE / "geometry.json").read_text())["full"])
    tiles = json.loads((xi.x.SEVEN / "geometry.json").read_text())["rotations"]["relations"][
        "tiles"
    ]
    out = {}
    for r in charts():
        n = r["centre"]
        if n not in xi.CENTRES:
            continue
        start = perf_counter()
        names = routes(n, graphs[n])
        initial = rebase(n, names, ())
        if initial != r["loops"]:
            raise ArithmeticError("original section")
        ref = xi.summary(columns(initial))
        table = {}
        for size in (1, 2):
            for deleted in combinations(range(len(names)), size):
                loops = rebase(n, names, deleted)
                table[deleted] = xi.summary(columns(loops))
        # Losing the original order four means losing the four-primary
        # exponent, separately from a fall in the rational rank.
        minimal = []
        for d, (_, rank, extra) in table.items():
            if (
                n == 3085553
                and not any(v % 4 == 0 for v in extra)
                and all(any(v % 4 == 0 for v in table[(j,)][2]) for j in d if len(d) > 1)
            ):
                minimal.append(d)
        examples = []
        for size in (1, 2):
            for torsion in (True, False):
                chosen = next(
                    (d for d in minimal if len(d) == size and bool(table[d][2]) == torsion), None
                )
                if chosen:
                    examples.append(
                        dict(
                            removed=chosen,
                            after=table[chosen],
                            marks=compare(n, names, chosen, tiles),
                        )
                    )
        out[n] = dict(
            original=ref,
            components=names,
            isolated=sum(len(f) == 1 for f in graphs[n].values()),
            single=[table[(j,)] for j in range(len(names))],
            pairs=[table[d] for d in combinations(range(len(names)), 2)],
            minimal=minimal,
            examples=examples,
        )
        times[n] = perf_counter() - start
    return out


def modular_rank(rows, p):
    piv = {}
    for v in rows:
        v = [x % p for x in v]
        while any(v):
            i = next(i for i, a in enumerate(v) if a)
            if i not in piv:
                piv[i] = [x * pow(v[i], -1, p) % p for x in v]
                break
            v = [(a - v[i] * b) % p for a, b in zip(v, piv[i])]
    return len(piv)


def refine(times, inputs):
    from .union import BASES, detail, flags, reduce_flags, select, observe, smith

    source = json.loads((inputs / "digits.json").read_text())
    out = []
    for n, r in source.items():
        start = perf_counter()
        names = r["components"]
        groups = {}
        for d, info in zip(combinations(range(len(names)), 2), r["pairs"], strict=True):
            if info[2] not in ([8], [2, 4], [3]) and list(d) not in r["minimal"]:
                continue
            loops = rebase(int(n), names, d)
            key = tuple(tuple(w) for w in loops)
            if key in groups:
                groups[key]["pairs"].append(d)
                continue
            width = len(loops)
            rows = {b: observe(loops, b) for b in BASES}
            matrix = select(rows, BASES)
            inv = smith(matrix)
            if [width, len(inv), [q for q in inv if q != 1]] != info:
                raise ArithmeticError("Smith")
            ranks = [modular_rank(matrix, p) for p in (2, 3, 5)]
            if ranks != [sum(q % p != 0 for q in inv) for p in (2, 3, 5)]:
                raise ArithmeticError("rank")
            levels, w = xi.layers(matrix, width, depth=4)
            by = [[[]] * 4]
            for mask in range(1, 64):
                sub = select(rows, [b for i, b in enumerate(BASES) if mask >> i & 1])
                by.append(flags(reduce_flags(sub, depth=4)))
            if list(map(len, levels)) != list(map(len, by[-1])):
                raise ArithmeticError("flags")
            profile = []
            for g in zip(*by):
                counts = detail([g[1 << i] for i in range(6)], g, width)
                profile.append(dict(diagonal=counts["diagonal"], full=counts["overcount"][-1]))
            groups[key] = dict(
                centre=int(n),
                pairs=[d],
                invariants=inv,
                rank235=ranks,
                certificates=w,
                dimensions=[width - len(v) for v in levels],
                profile=profile,
            )
        out.extend(groups.values())
        times[n] = perf_counter() - start
    return out
