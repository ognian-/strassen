"""Integer relations between signed physical returns at different dates."""

import json
from itertools import combinations

from ._dated import audit, basis_groups, dependence, time_course
from .loops import ledger

REQUIRES = ("loops",)
BIG = (30, 44, 76)


def available(inputs):
    src = json.loads((inputs / "loops.json").read_text())
    return {j: [list(map(int, w.split())) for w in rows] for j, rows in src["moves"]}


def support(data, names, pairs, focus):
    support = set()
    for ij in combinations(names, 2):
        if focus not in ij:
            continue
        for rel in pairs[ij]:
            row = {}
            for (j, k), x in rel.items():
                if j == focus:
                    for i, y in data[j][k].items():
                        row[i] = row.get(i, 0) + x * y
            support.update(i for i, v in row.items() if v)
    return sorted({i for r in data[focus] for i in r} - support)


def check(groups, law):
    data = basis_groups(groups, law)
    pair = {p: list(dependence(data, p)) for p in combinations(data, 2)}
    triples = []
    marks = []
    for group in combinations(data, 3):
        relations, gap, fail = audit(data, group, pair)
        assert bool(gap) == bool(fail)
        triple = [len(pair[p]) for p in combinations(group, 2)]
        if gap:
            marks.append([group, [support(data, group, pair, j) for j in group]])
        triples.append([group, triple, relations, gap])
    relations, gap, fail = audit(data, tuple(data), pair)
    assert bool(gap) == bool(fail)
    return {
        "ranks": [len(v) for v in data.values()],
        "triples": triples,
        "missing": marks,
        "all": [relations, gap],
        "last": support(data, tuple(data), pair, 118),
    }


def calendar(events):
    price = []
    for L, r, S, gap, miss, (ab, ac, bc) in events:
        # Project the joint kernel onto the first and the last accounts.
        # EARLY measures the quotient by direct deferrals from A to C.
        initial = S - bc
        final = S - ab
        common = ab + ac + bc - (S - gap)
        assert min(common, initial - ac, final - ac) >= 0
        assert miss == int(gap > 0)
        price.append([L, initial, initial - ac, ac, final, common])
    return price


def run(times=None, inputs=None):
    words = available(inputs)
    groups = {j: list(map(ledger, rows)) for j, rows in words.items()}
    cuts = {law: check(groups, law) for law in ("all", "old", "exterior", "old-fixed")}
    trials = sorted(
        ((len(v), j, ledger(v)) for j, g in words.items() for v in g),
        key=lambda q: q[:2],
    )
    events = time_course([t for t in trials if t[1] in BIG])
    course = time_course(trials)
    L = 24
    data = basis_groups(
        {j: [r for l, i, r in trials if i == j and l <= L] for j in BIG}, "all"
    )
    pair = {p: list(dependence(data, p)) for p in combinations(BIG, 2)}
    single = support(data, BIG, pair, 30)
    assert 591 in single
    return {
        "order": list(groups),
        "cuts": cuts,
        "big": events,
        "calendar": calendar(events),
        "all": course,
        "l24": single,
    }
