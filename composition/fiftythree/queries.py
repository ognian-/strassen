"""Static equality observations for service choices under a marked deadline."""

import json
from collections import defaultdict
from itertools import combinations, product

from ..fiftytwo.jones import bits
from .versions import relations


def outcome(row, caps, kind):
    return (
        {tuple(z) for z in product(*(row[j][1] for j in caps))}
        if kind == "pick"
        else {tuple((row[j][0] if kind == "bill" else tuple(row[j][1])) for j in caps)}
    )


def solve(X, kind, errors):
    from pysat.card import ITotalizer
    from pysat.solvers import Solver

    obs = sorted(
        {a ^ b for a, b in combinations(X, 2) if X[a].isdisjoint(X[b])},
        key=lambda m: (m.bit_count(), m),
    )
    need = 2 * errors + 1
    assert min(t.bit_count() for t in obs) >= need
    narrow = []
    for t in obs:
        if not any((t & u) == u for u in narrow):
            narrow.append(t)

    def test(C):
        B = defaultdict(list)
        for t in X:
            B[t & C].append(t)
            if errors:
                for j in bits(C):
                    B[(t & C) ^ (1 << j)].append(t)
        cuts = set()
        for V in B.values():
            if set.intersection(*(X[t] for t in V)):
                continue
            bad = V.copy()
            for a in V:
                W = [t for t in bad if t != a]
                if not set.intersection(*(X[t] for t in W)):
                    bad = W
            M = 0
            for t in bad:
                M |= bad[0] ^ t
            cuts.add(M & ~C)
        return cuts, len(B)

    with (
        ITotalizer(lits=list(range(1, 29)), ubound=28, top_id=28) as total,
        Solver(name="glucose4", bootstrap_with=total.cnf.clauses) as solver,
    ):
        for t in narrow:
            # At least 1 or 3 live questions on this pair.
            for J in combinations(bits(t), need - 1):
                solver.add_clause([i + 1 for i in bits(t) if i not in J])
        extra = 0
        for b in range(29):
            while solver.solve(assumptions=[-total.rhs[b]] if b < 28 else []):
                C = sum(1 << (j - 1) for j in solver.get_model() if 0 < j <= 28)
                U, n = test(C)
                if not U:
                    assert C.bit_count() == b
                    return [kind, errors, len(narrow), extra, b, list(bits(C)), n]
                for t in sorted(U):
                    # An unasked coordinate on which these states vary is
                    # indispensable. A constant question would preserve the bad transcript.
                    assert t
                    solver.add_clause([i + 1 for i in bits(t)])
                    extra += 1
    raise AssertionError()


def study(T):
    out = []
    for caps in [(0,), (1,), (0, 1)]:
        for kind in ("pick", "set", "bill"):
            X = {}
            for w, x, h, R in T:
                E = relations(w)
                U = outcome(R, caps, kind)
                assert X.setdefault(E, U) == U
            for errors in (0, 1):
                out.append([[n + 3 for n in caps], *solve(X, kind, errors)])
    return out


def run(times, inputs):
    z = json.loads((inputs / "versions.json").read_text())
    return [study(t["all"]) for t in z["panels"]]
