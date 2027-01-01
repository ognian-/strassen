"""Price a shared physical row independently from an ordinal or an entire program."""

from collections import Counter
from itertools import combinations as choose

from ..sixtyone.observations_lookup import past, verify
from ._write import emit


def menu(label, rows):
    groups = {}
    for h, q, j, p, S in rows:
        key = {
            "row": (h, q, j),
            "ordinal": j,
            "physical": p,
            "program": (h, q),
            "bank": h,
            "global": 0,
        }[label]
        groups.setdefault(key, set()).update(S)
    edges = {p for S in groups.values() for p in choose(sorted(S), 2)}
    return {k: sorted(S) for k, S in groups.items()}, sorted(edges)


def run():
    T = past(61, "observations_lookup")
    one, two = T["codes"]
    P = sorted(one + two)
    rows = []
    for h, q, _, panels in T["upper"]:
        for k, _, L, _ in panels:
            if k == 3:
                for j, p, A, _ in L:
                    row = {x % 858 for x in A} & set(P)
                    assert row
                    rows.append((h, q, j, p, sorted(row)))
    U = sorted({x for *_, row in rows for x in row})

    def check(flip):
        for h, q, S, panels in T["upper"]:
            for k, rule, L, fees in panels:
                G = {}
                for j, p, A, B in L:
                    R = [
                        int(x % 858 in P)
                        + int(k == 3 and ((x % 858 in two) ^ (x % 858 in flip)))
                        for x in A
                    ]
                    if k == 3 and any(x % 858 in flip for x in A):
                        R = [3 - t if t else 0 for t in R]
                    assert R == B
                    G[j] = R
                assert verify(G, S, k, rule) == fees

    tables = list(choose(P, 5))
    results = {}
    valid = {}
    for label in ("row", "physical", "ordinal", "program", "bank", "global"):
        V, E = menu(label, rows)

        def code(Q, E=E):
            return tuple((a in Q) ^ (b in Q) for a, b in E)

        C = Counter(map(code, tables))
        orientation = Counter(
            tuple(sorted((set(R) ^ set(two)) & set(U)))
            for R in tables
            if code(R) == code(two)
        )
        for F in orientation:
            if F not in valid:
                check(F)
                valid[F] = True
        costs = [sum(S[0] in F for S in V.values()) for F in orientation]
        masks = Counter(costs)
        results[label] = [
            len(V),
            len(E),
            len(C),
            C[code(two)],
            len(orientation),
            sorted(masks.items()),
            list(map(list, V.items())),
        ]
    return {"rows": rows, "tested": len(valid), "counts": results}


if __name__ == "__main__":
    emit(run)
