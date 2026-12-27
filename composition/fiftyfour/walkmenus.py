"""Public or private timing of edge, power and erasure information."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import accumulate, pairwise
from math import prod

from ..liv_pilot.flows import cyclic, lags
from ._walkmenus import (
    blockers,
    conflict,
    cover,
    cuts,
    fault_price,
    ids,
    mask,
    minimal,
    pack,
    pairs,
)


def split(R, t, key, M):
    A = defaultdict(list)
    for i, j in pairs(R, t, key):
        A[R[i][key]].append((i, j))
    depth = Counter()
    for P in A.values():
        C = cover({conflict(R, i, j, M) for i, j in P})
        depth[-1 if C is None else len(C)] += 1
    return sorted(depth.items())


def restore(R, P, known):
    out = {}
    for test in ("marked", "word", "turns"):
        groups = defaultdict(set)
        all_cases = set()
        by_loss = defaultdict(set)
        for h, i, j in P:
            X = conflict(R, i, j, test)
            by_loss[h].add(X)
            groups[h, R[i][known]].add(X)
            all_cases.add(X)

        def price(S):
            W = cover(S)
            return len(W) if W is not None else -1

        out[test] = [
            cover(all_cases),
            sorted(Counter(price(M) for M in by_loss.values()).items()),
            sorted(Counter(price(M) for M in groups.values()).items()),
            sum(not conflict(R, i, j, test) for _, i, j in P),
        ]
    return out


def spares(B, Z, full):
    """Can one *other* cell restore a complete fixed menu after a known loss?"""
    if any(not (b & Z) for b in B):
        return None
    failures = []
    for h in ids(Z):
        lost = 1 << (h - 1)
        unmet = [b for b in B if b & Z == lost]
        if unmet:
            others = full ^ Z
            for b in unmet:
                others &= b
            failures.append([h, list(ids(others))])
    return failures


def measure(R, t, name, known, menus):
    cases = defaultdict(set)
    all_constraints = set()
    failures = [[] for _ in menus]
    missed = [0] * len(menus)
    examples = {}
    n = 0
    for i, j in pairs(R, t, known):
        n += 1
        U = tuple(
            sorted(
                {mask(h) for h in cuts(R, i, j, name)}, key=lambda a: (a.bit_count(), a)
            )
        )
        assert U
        B = blockers(U)
        cases[R[i][known]].update(B)
        for b in B:
            examples.setdefault(b, (i, j))
        all_constraints.update(B)
        for m, Z in enumerate(menus):
            if not any(a & Z == a for a in U):
                missed[m] += 1
                continue
            need = Z
            for u in U:
                if u & Z == u:
                    need &= u
            failures[m].extend((h, i, j) for h in ids(need))
    B = minimal(all_constraints)
    parts = fault_price(B)
    sizes = [
        [sum(P[2][a][0] for P in parts), prod(P[2][a][1] for P in parts)]
        for a in range(4)
    ]
    late = [cover(v) for v in cases.values()]
    early = [v for G, _, _ in parts for v in cover([b for b in B if b & mask(G)])]
    assert len(early) == sizes[0][0]
    assert all(mask(early) & x for x in all_constraints)
    return {
        "pairs": n,
        "early": early,
        "late": sorted(Counter(map(len, late)).items()),
        "late_digest": sha256(repr(late).encode()).hexdigest(),
        "rules": [[list(ids(b)), *examples[b]] for b in B],
        "spares": [spares(B, Z, menus[-1]) for Z in [*menus, mask(early)]],
        "parts": parts,
        "prices": sizes,
        "losses": [
            [
                Z.bit_count(),
                q,
                len(P),
                len({h for h, i, j in P}),
                restore(R, P, known),
            ]
            for Z, q, P in zip(menus, missed, failures, strict=True)
        ],
    }


def timeonly(R):
    out = {}
    for k in ("power", "period", "edge", "both"):
        p = list(pairs(R, "word", k))
        out[k] = {
            "classes": len({a[k] for a in R}),
            "pairs": len(p),
            "time": {
                v: [cover({conflict(R, i, j, v) for i, j in p}), split(R, "word", k, v)]
                for v in ("turns", "marked", "word")
            },
        }
    return out


def run(times, inputs):
    R, *menus = pack(3)
    line = []
    for a in R:
        jumps = a["word"]
        P = tuple(accumulate(jumps, initial=0))
        c = lags(tuple((d, 0) for d in jumps))
        E = tuple(sorted(pairwise(P)))
        line.append(
            {
                "word": jumps,
                "marked": P[1:],
                "turns": a["turns"],
                "edge": E,
                "power": c,
                "period": cyclic(c),
                "both": (E, c),
            }
        )
    return {
        "linear": timeonly(line),
        "square": timeonly(R),
        "sites": {
            t: {
                k: measure(R, t, h, k, list(map(mask, menus)))
                for k in ("edge", "power", "period", "both")
            }
            for t, h in (("word", "K"), ("free", "Q"))
        },
    }
