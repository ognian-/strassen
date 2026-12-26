"""Recheck both row spaces and recover every admissible response at all ties."""

from itertools import combinations
from tempfile import TemporaryDirectory

from ..fiftythree._flats import catalogue, make, short, sweep
from ..fiftythree.normals import dot, menu
from ..fortyseven.common import get
from ._reserve import (
    LIST,
    MASKS,
    STOP,
    TABLE,
    bits,
    feasible,
    mask,
    near,
    quote,
    replacements,
    sums,
)
from .common import past


def census(V):
    systems = TABLE["systems"]
    cheap = TABLE["banks"]
    proof = past(51, "banks")["proof"]
    for i, (r, t, M) in enumerate(proof + [p[1:] for p in TABLE["extra"]]):
        assert any(t)
        assert mask(k for k, a in enumerate(systems[r]) if dot(t, a)) == M
        if i < len(LIST):
            assert M == LIST[i]
    assert set(MASKS.values()) == {v[2] for v in proof} | {
        p[-1] for p in TABLE["extra"]
    }
    sources = set()
    counts = []
    with TemporaryDirectory() as d:
        path = make(d)
        for A, control in zip(systems, TABLE["catalogues"], strict=True):
            G, h, H = sweep(A, d, path)
            c = catalogue(A, cheap, G, h, H)
            sources.update(c["relevant"])
            c["relevant"] = [TABLE["menu"]["masks"].index(v) for v in c["relevant"]]
            assert c == control
            counts.append(c["counts"])
            for (q, B), z in V.items():
                z.update(short(H, G, set(bits(B)), q + 1))
    cuts = menu(sorted(sources), cheap, LIST)
    cuts["pairs"] = [list(p) for p in cuts["pairs"]]
    assert cuts == TABLE["menu"]
    t = [
        mask(i for i, m in enumerate(cuts["masks"]) if (m & b).bit_count() < 3)
        for b in cheap
    ]
    assert all(x & y for x, y in combinations(t, 2))
    x, y, z = [t[i] for i in cuts["triple"]]
    assert not x & y & z
    return {
        "ranks": counts,
        "cheaper": len(cheap),
        "triple": cuts["example"],
        "one": cuts["covered"],
        "pairs": len(cuts["pairs"]),
        "old": cuts["old"],
    }


def full(rows, V):
    out = []
    for row in rows:
        q = row["q"]
        result = []
        for i, k in enumerate(row["target"]):
            trial = []
            for b, relaxed in row["candidates"][i]:
                options = replacements(b, q, V[q, b])
                actual = quote(b, options, bool(i))
                assert actual is None or actual >= relaxed
                if actual is not None and actual <= k:
                    assert actual == k and STOP not in options.values()
                trial.append([b, actual])
            winners = [b for b, v in trial if v == k]
            assert (k is not None) == bool(winners)
            if winners:
                assert mask(TABLE["chosen"][q - 1][-1]) in winners
            result.append({"best": k, "final": trial, "ties": winners})
        out.append(result)
    return out


def run(times, inputs):
    rows = get("returnbanks", inputs)["lower"]
    V = {(r["q"], b): set() for r in rows for v in r["candidates"] for b, p in v}
    # Independent check at no and one static erasure.
    low = []
    for q in (1, 2):
        price = TABLE["prices"][q - 1][2]
        pool = [b for b in near(q, 0) if feasible(b, q, MASKS.values())]
        V.update({(q, b): set() for b in pool})
        low.append([q, price, pool])
    audit = census(V)
    pairs = []
    for q, price, pool in low:
        good = sorted(b for b in pool if feasible(b, q, V[q, b]))
        assert good and all(sums(b) == price for b in good)
        pairs.append([q, len(pool), good])
    final = full(rows, V)
    # A maximal hit mask can veto an action only if it has at most q
    # installed hits. Save the union, with multiplicities of roles implicit.
    return {
        "audit": audit,
        "small": pairs,
        "front": final,
        "all": [[q, b, len(z)] for (q, b), z in sorted(V.items())],
        "catalogue": sorted(set().union(*V.values())),
    }
