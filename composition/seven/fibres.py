"""One functional on the whole mod-four fibre and explicit factor changes."""

import json
from itertools import permutations, product

from ..campaign6 import ARCHIVE
from ..geometry import evaluate
from ..six.contact import SHAPE, bits, digit, fibres, minimum_recipes, replay


def unit(v):
    return next(x for x in v if x % 2)


def mul(s, v):
    return tuple(s * x % 4 for x in v)


def normalize(t):
    x, y, z = t
    a, b = unit(x), unit(y)
    return mul(a, x), mul(b, y), mul(a * b, z)


def canonical(row):
    return tuple(sorted(map(normalize, row)))


def neighbours(row):
    """Elementary GL(2,Z/4) changes on terms with one common primitive leg."""
    for i, j in permutations(range(len(row)), 2):
        for m in range(3):
            x, y = [list(r[m:] + r[:m]) for r in (row[i], row[j])]
            u = unit(x[0]) * unit(y[0])
            if mul(u, y[0]) != x[0]:
                continue
            y[0] = x[0]
            y[1] = mul(u, y[1])
            for s in (1, 2, 3):
                new = list(row)
                a = (x[0], tuple((a + s * b) % 4 for a, b in zip(x[1], y[1])), x[2])
                b = (y[0], y[1], tuple((b - s * a) % 4 for b, a in zip(y[2], x[2])))
                new[i], new[j] = [t[-m:] + t[:-m] for t in (a, b)]
                yield canonical(new)


def components(rows):
    index = {r: i for i, r in enumerate(rows)}
    adj = [{index[s] for s in neighbours(row)} for row in rows]
    if len(index) != len(rows) or any(i not in adj[j] for i, a in enumerate(adj) for j in a):
        raise ArithmeticError("orbit")
    seen = set()
    for i in range(len(rows)):
        if i not in seen:
            group = {i}
            while new := set.union(*(adj[j] for j in group)) - group:
                group |= new
            seen |= group
            yield sorted(group)


def pack(sparse):
    return sum(1 << j for j in sparse)


def witness(systems):
    constraints = sorted(
        {(pack(c), 0) for s in systems for c in s.columns} | {(pack(s.rhs), 1) for s in systems}
    )
    eq = {}
    for x, b in constraints:
        while x:
            k = x.bit_length() - 1
            if k not in eq:
                eq[k] = (x, b)
                break
            u, v = eq[k]
            x ^= u
            b ^= v
        else:
            if b:
                return None

    def signature(mask):
        return sum(((mask & x).bit_count() % 2) << j for j, (x, b) in enumerate(eq.values()))

    want = sum(b << j for j, (x, b) in enumerate(eq.values()))
    probes = {}
    for xyz in product(range(1, 16), repeat=3):
        m = evaluate(SHAPE, (xyz,))
        probes.setdefault(signature(m), xyz)
    factors = None
    if want in probes:
        factors = [probes[want]]
    else:
        for t, xyz in probes.items():
            if want ^ t in probes:
                factors = [xyz, probes[want ^ t]]
                break
    if factors:
        mask = evaluate(SHAPE, factors)
    else:
        mask = 0
        for k, (x, b) in sorted(eq.items()):
            if (mask & x).bit_count() % 2 != b:
                mask |= 1 << k
    if any((x & mask).bit_count() % 2 != b for x, b in constraints):
        raise ArithmeticError("dual")
    return dict(mask=mask, factors=factors, dimension=64 - len(eq))


def analyse(t):
    target = bits(SHAPE, t)
    minima = tuple(minimum_recipes(SHAPE, t, 5))
    groups, sizes = fibres(minima, target, 2)
    rows = [canonical(r) for _, g in groups for r in g]
    labels = [i for i, (_, g) in enumerate(groups) for _ in g]
    systems = [digit(SHAPE, r, target, precision=2) for r in rows]
    if not rows or any(s.dual is None for s in systems):
        raise ArithmeticError("unexpected lift")
    orbits = list(components(rows))
    probe = witness(systems)
    report = dict(tensor=t, sizes=sizes, presentation=labels, orbits=orbits, probe=probe)
    if not probe:
        report["local"] = [witness([systems[i] for i in group]) for group in orbits]
        report["by_presentation"] = [
            witness([s for i, s in zip(labels, systems) if i == j]) for j in sorted(set(labels))
        ]
        return report

    def read(v):
        return sum(x for j, x in enumerate(v) if probe["mask"] >> j & 1) % 8

    residues = [[read(replay(SHAPE, [t])) for t in row] for row in rows]
    if any((read(target) - sum(r)) % 8 != 4 for r in residues):
        raise ArithmeticError("reading")
    return dict(report, target=read(target), residues=residues)


def run():
    data = json.loads((ARCHIVE / "contact.json").read_text())
    return {f["trial"]: analyse(f["tensor"]) for f in data["natural"]["failures"] if not f["probe"]}
