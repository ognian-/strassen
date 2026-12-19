"""Survival of the mod-sixteen duals after adding subsets of a fresh base family."""

import json
from itertools import combinations
from time import perf_counter

from ..campaign12 import ARCHIVE as XII
from ..campaign13 import ARCHIVE as XIII
from ..fourteen.digits import u, x
from ..geometry import basis, indices
from .rdic import FRESH


def study(loops, cert):
    old = [r for b in u.BASES for r in u.observe(loops, b)]
    extras = [u.observe(loops, b) for b in FRESH]
    f = cert["functional"]
    h = cert["direction"]
    dims = []
    dies = []
    stale = []
    survivors = []

    # Only the preceding flag can absorb the functional. The original
    # marked combination remains present after any additions.
    def visit(m, i, state):
        if i:
            visit(m, i - 1, state)
            visit(m | 1 << (i - 1), i - 1, u.reduce_flags(extras[i - 1], state, depth=4))
            return
        prev, now = u.flags(state)[2:]
        if m != len(dims) or len(basis(now + [f])) != len(now):
            raise ArithmeticError("dual")
        dims.append([len(prev), len(now)])
        lost = len(basis(prev + [f])) == len(prev)
        dies.append(lost)
        stale.append(any((h & v).bit_count() % 2 for v in prev))
        if not lost:
            survivors.append(m)

    visit(0, len(FRESH), u.reduce_flags(old, depth=4))
    minimal = [
        m for m, v in enumerate(dies) if v and all(not dies[m ^ (1 << j)] for j in indices(m))
    ]
    maximal = [m for m in survivors if all(dies[m | 1 << j] for j in indices(m ^ 4095))]
    witnesses = []
    for m in maximal:
        rows = old + [r for j in indices(m) for r in extras[j]]
        levels, proof = u.layers(rows, len(loops), depth=4)
        candidate = next(
            c["direction"] for c in proof if c["k"] == 4 and (c["direction"] & f).bit_count() % 2
        )
        if any((v & candidate).bit_count() % 2 for v in levels[2]):
            raise ArithmeticError("witness")
        witnesses.append([m, candidate])
    for m, lost in enumerate(dies):
        if lost != any(k & m == k for k in minimal) or lost == any(m & k == m for k in maximal):
            raise ArithmeticError("monotonicity")
    counts = []
    for j in range(len(FRESH) + 1):
        ids = [i for i in range(len(dies)) if i.bit_count() == j]
        counts.append(
            [
                len(ids),
                sum(not dies[i] for i in ids),
                sum(not stale[i] for i in ids),
                sum(dims[i][1] > dims[i][0] for i in ids),
            ]
        )

    def first(rows):
        for size in range(1, len(rows) + 1):
            hits = []
            for ids in combinations(range(len(rows)), size):
                state = u.reduce_flags([rows[i] for i in ids], base, depth=3)
                current = u.flags(state)[-1]
                if len(basis(current + [f])) == len(current):
                    hits.append(ids)
            if hits:
                return hits
        return []

    base = u.reduce_flags(old, depth=3)
    small = [first(rows) for rows in extras]
    return dict(
        small=small,
        functional=f,
        by_size=counts,
        minimal=minimal,
        maximal=witnesses,
        singles=[dims[1 << i] for i in range(len(FRESH))],
        full=dims[-1],
    )


def run(times, inputs):
    panel = json.loads((XII / "digits.json").read_text())
    out = []
    for block in json.loads((XIII / "digits.json").read_text()):
        n = block["centre"]
        for g in block["groups"]:
            t = perf_counter()
            loops = x.rebase(n, panel[str(n)]["components"], g["deleted"])
            out.append(dict(deleted=g["deleted"], **study(loops, g["local"])))
            times[str(g["deleted"])] = perf_counter() - t
    return dict(extra=FRESH, groups=out)
