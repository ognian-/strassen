"""Typed composition, exact histories and what happens after projection."""

from collections import Counter, defaultdict
from functools import cache
from itertools import product, permutations
from ..fortysix.compiler import graph, plan, model
from ..fortyseven.common import past


def compiler():
    program = plan(past(45, "third")["cases"][1874][1:])
    m, L, E, V = graph(program)
    ops = model(program, 0)[0]
    start = V(m)
    todo = [m]
    masks = {m}
    while todo:
        for i, y in E(todo.pop()):
            if y not in masks:
                masks.add(y)
                todo.append(y)

    @cache
    def ancestors(i):
        if i not in ops:
            return 0
        closure = 1 << i
        for j in ops:
            if ops[i] >> j & 1:
                closure |= ancestors(j)
        return closure

    for v in masks:
        done = 0
        for j in L(v):
            done |= ancestors(j)
        assert m ^ done == v
    viable = [v for v in sorted(masks) if V(v)[2] < 999]

    # The cut cost is <=5 and a path has 49 states, so 999 is a true infinity.
    def key(v, level):
        live = L(v)
        residue = sum(j for j, k in live.items() if k == 1) % 2
        counts = tuple(sorted(min(3, k) for k in live.values()))
        enabled = tuple(sorted(i for i, y in E(v) if V(y)[2] < 999))
        return [
            (len(live),),
            (counts, residue),
            (counts, residue, enabled),
            enabled,
            tuple(sorted(live)),
        ][level]

    rows = []
    for level in range(5):
        groups = defaultdict(list)
        for v in viable:
            groups[key(v, level)].append(v)
        equal = sum(
            len({V(v)[2] for v in group}) == 1 and len(group) > 1
            for group in groups.values()
        )
        split = sum(len({V(v)[2] for v in group}) > 1 for group in groups.values())
        symbol_split = sum(
            len({key(v, 3) for v in group}) > 1 for group in groups.values()
        )
        rows.append(
            dict(
                groups=len(groups),
                tied_merges=equal,
                price_conflicts=split,
                first_gate_conflicts=symbol_split,
            )
        )
    # Independent recursive classification by full successful labelled continuation language.
    ids = {}
    index = {}
    for v in viable:
        node = tuple(sorted((i, ids[y]) for i, y in E(v) if y in ids))
        ids[v] = index.setdefault(node, len(index))
    assert len(index) == len(viable)
    bad = []
    for row in past(47, "trace")["control"]:
        for v, x, i, _, _, _, _, _ in row[-1]:
            if i not in dict(E(v)):
                bad.append((v, x, i, sorted(dict(E(v))), sorted(dict(E(x)))))
    return dict(cost=start, states=len(masks), languages=len(index), rows=rows, bad=bad)


def spans():
    # Orbit addition on residues mod 7 up to simultaneous sign.
    def q(x):
        return min(x % 7, (-x) % 7)

    def plus(a, b):
        return {q(a + b), q(a - b)}

    mismatches = []
    triples = defaultdict(list)
    for x, y, z in product(range(7), repeat=3):
        triples[q(x), q(y), q(z), q(x + y + z)].append((q(x + y), q(y + z)))
    for a, b, c, z in product(range(4), repeat=4):
        left = {u for u in plus(a, b) if z in plus(u, c)}
        right = {v for v in plus(b, c) if z in plus(a, v)}
        t = triples[a, b, c, z]
        assert left == {u for u, v in t} and right == {v for u, v in t}
        if len(left) != len(right):
            mismatches.append([a, b, c, z, len(left), len(right), len(t)])
    return mismatches


def pentagon():
    laws = Counter()
    for table in product(range(2), repeat=4):

        def f(a, b):
            return table[2 * a + b]

        assoc = all(
            f(a, f(b, c)) == f(f(a, b), c) for a, b, c in product(range(2), repeat=3)
        )
        comm = table[1] == table[2]
        flat = True
        for a, b, c, d in product(range(2), repeat=4):
            levels = [
                f(f(f(a, b), c), d),
                f(f(a, f(b, c)), d),
                f(a, f(f(b, c), d)),
                f(a, f(b, f(c, d))),
                f(f(a, b), f(c, d)),
            ]
            flat &= len(set(levels)) == 1
        laws[f"assoc={assoc} comm={comm} pentagon_values={flat}"] += 1
    return laws


def seam():
    # Binary fixed relations around a triangle. All local domains full.
    valid = []
    for parities in product(range(2), repeat=3):
        lifts = [
            x
            for x in product(range(2), repeat=3)
            if all(x[i] ^ x[(i + 1) % 3] == p for i, p in enumerate(parities))
        ]
        valid.append([parities, len(lifts)])
    return valid


def words():
    # Project cuts after two addressed slots of xxyy, erasing repeated labels.
    cuts = Counter()
    for word in permutations("xxyy"):
        cuts[word[:2].count("x")] += 1
    return [cuts[i] for i in range(3)]


def run():
    return dict(
        compiler=compiler(),
        hyperaddition=spans(),
        laws=pentagon(),
        gluing=seam(),
        cuts=words(),
    )
