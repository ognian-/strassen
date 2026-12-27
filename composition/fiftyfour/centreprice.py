"""Universal advance prices with common suffix counts or private eligibility."""

from collections import Counter
from itertools import combinations

from ._angular import (
    check,
    clique_prices,
    cliques,
    digit,
    elements,
    grouping,
    incidence,
    independent,
    linear,
    log_digest,
    mask,
    refuse,
    rep,
    rows,
    test_graph,
    triples,
)

# A character per centre in label order. An advance symbol is the character.
CERTIFICATES = {
    False: {
        "common": "01102345563207747725664146523701",
        "interval": "01234453556732722066848818806734",
        "arbitrary": "01234567889a6bba3145607921543a60",
    },
    True: {
        "common": "01222033331110011002013000233200",
        "interval": "01222034334120141213413304030003",
        "arbitrary": "01023243415123452035451210000000",
    },
}


def upper(parts, ordered, mode):
    check(parts)
    data = []
    for P in rows(ordered):
        if mode == "common":
            data.append(clique_prices(parts, P))
        else:
            layer = [test_graph(grouping(P, H, mode), mode) for H in parts]
            assert None not in layer
            data.append(layer)
    return data


def absence(H):
    for r, P in enumerate(rows(False), 1):
        for C in cliques(incidence(P, H)):
            if not any(C & a == C for a in P):
                return r, C
    return None


def incompatible(T):
    # All groups which survive the three-destination test. Use every
    # maximal clique on surviving groups for a stronger necessary test.
    G = list(independent(T, 2**32 - 1))
    found = Counter()
    safe = []
    example = None
    for H in G:
        cut = absence(H)
        if cut:
            r, C = cut
            found[C.bit_count()] += 1
            if example is None:
                example = [r, *rep([H, C])]
        else:
            safe.append(H)
    top = max(h.bit_count() for h in safe)
    largest = [h for h in safe if h.bit_count() == top]
    disjoint = [
        sum(
            all(not a & b for a, b in combinations(L, 2))
            for L in combinations(largest, i)
        )
        for i in range(1, 5)
    ]
    assert top == 5 and len(largest) == 29 and disjoint == [29, 29, 3, 0]
    assert 5 * 3 + 4 * 4 < 32
    # A shorter dual certificate, in integer units.
    weights = [0 if i in (17, 19, 24, 26) else 2 if i == 2 else 1 for i in range(1, 33)]
    assert sum(weights) == 29
    assert max(sum(weights[i] for i in elements(H)) for H in safe) == 4
    return {
        "survive_three": sorted(Counter(h.bit_count() for h in G).items()),
        "survive_cliques": sorted(Counter(h.bit_count() for h in safe).items()),
        "witness_sizes": sorted(found.items()),
        "example": example,
        "maximal_size": rep(largest),
        "disjoint": disjoint,
        "weights": weights,
    }


def interval_dual(T, ordered):
    if ordered:
        weights = [2, 1, 2, 2, 1, 2, 1, 1, 2, 1, 2, 2, 0, 1, 1] + [0] * 17
        q, k = 5, 4
    else:
        weights = [int(i not in (17, 19, 21, 22, 26, 30, 31)) for i in range(1, 33)]
        q, k = 3, 8
    V = mask(i for i, w in enumerate(weights) if w)
    L = list(independent(T, V))
    assert sum(weights) == q * k + 1
    assert max(sum(weights[i] for i in elements(h)) for h in L) == q
    return {"weights": weights, "budget": q, "groups": len(L)}


def linear_control(T, ordered):
    k = 2 if ordered else 3
    F = linear(k)
    refusals = []
    for basis, parts in F:
        check(parts)
        bad = next((x for x in T if any(h & x == x for h in parts)), None)
        assert bad
        refusals.append([basis, bad])
    assert len(F) == 155
    # The low k+1 bits, with the same upper certificate as arbitrary hints.
    parts = tuple(mask(range(i, 32, 1 << (k + 1))) for i in range(1 << (k + 1)))
    data = upper(parts, ordered, "common")
    return {
        "refused": k,
        "kernels": len(refusals),
        "digest": log_digest(refusals),
        "low_bits": k + 1,
        "readback": log_digest(data),
    }


def layer(ordered, mode):
    parts = digit(CERTIFICATES[ordered][mode])
    proof = upper(parts, ordered, mode)
    T = triples(ordered, mode)
    assert all(not any(h & t == t for h in parts) for t in T)
    if mode == "common" and not ordered:
        lower = incompatible(T)
    elif mode == "interval":
        lower = interval_dual(T, ordered)
    elif mode == "arbitrary" and not ordered:
        L = mask(i for i in range(25) if i not in (4, 6))
        P = rows(False)[1]
        assert all(P[i] & P[j] for i, j in combinations(elements(L), 2))
        assert L.bit_count() == 23
        lower = {"radius": 2, "pairwise": rep([L])[0]}
    else:
        V = (
            mask([0, 1, 2, 3, 5, 6, 7, 9, 10, 11, 14])
            if mode == "common"
            else mask(i for i in range(26) if i not in (16, 21))
        )
        lower = refuse(T, len(parts) - 1, V)
    out = {
        "parts": rep(parts),
        "upper": proof,
        "triangles": len(T),
        "digest": log_digest(sorted(T.items())),
        "lower": lower,
    }
    if mode == "common":
        out["linear"] = linear_control(T, ordered)
    return out


def run(times, inputs):
    result = {
        ("ordered" if o else "jump"): {m: layer(o, m) for m in M}
        for o, M in CERTIFICATES.items()
    }
    for key, sizes in (("ordered", [4, 5, 6]), ("jump", [8, 9, 12])):
        assert [len(t["parts"]) for t in result[key].values()] == sizes
    return result
