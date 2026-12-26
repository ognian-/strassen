"""The complete upper and fourth-level profiles for all 36 purchased positions."""

from collections import Counter

from gmpy2 import mpq as Q

from ._takeover import (
    bank,
    coefficient,
    decimal,
    dot,
    order,
    point,
    transitions,
    vertices,
)


def profile(k):
    V = vertices(k)
    cases = []
    count = Counter()
    for r, f in enumerate(bank()[1]):
        assert f[1] != f[2]
        row = transitions(k, r)
        assert row[0][1] == 0
        count["profiles"] += 1
        for idx, (i, _s, _v, tied, chords) in enumerate(row):
            if idx:
                assert len(tied) == 2 and len(chords) == 1
                count["segments" if chords[0][0] else "isolated"] += 1
                count["comparison_points"] += chords[0][1]
            assert i in tied
        _, b = coefficient(f, V[row[0][0]], k)
        cases.append(
            {
                "row": r,
                "derivative": str(Q(abs(f[1] - f[2]), -bank()[0][8][0])),
                "zero": str(1 / b),
                "events": row,
            }
        )
    indices = sorted({i for c in cases for i, *_ in c["events"]})
    contacts = [point(k, i) for i in indices]
    if k == 4:
        assert all(
            len(v["above"]) == 3 and set(v["extras"]) <= {1} and not v["equal"]
            for v in contacts
        )
    return {
        "size": len(V),
        "contacts": contacts,
        "sweep": dict(count),
        "rows": cases,
    }


def run(times, inputs):
    K, A, B = bank()
    # Optional magnitudes are dominated individually throughout.
    assert all(max(abs(dot(f, u)) for f in A) < order(u, 1) for u in vertices(1))
    # Comparing a convex maximum to a linear reading on each face.
    floor, i = min((Q(order(u, 4), order(u, 1)), i) for i, u in enumerate(vertices(4)))
    assert floor > Q(8, 100)
    return {
        "D": profile(1),
        "P": profile(4),
        "identities": [len(K), len(A), len(B), sum(b & 2 != 0 for b in B)],
        "fourth": [str(floor), decimal(floor), point(4, i)],
    }
