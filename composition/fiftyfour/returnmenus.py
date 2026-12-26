"""Smallest normal menus certifying every response on all optimal starts."""

from functools import reduce
from operator import or_

from ..fiftythree.normals import realize
from ..fortyseven.common import get
from ._hitmenus import hitting, narrow
from ._reserve import ALL, LIST, MASKS, TABLE, bits, mask


def rows(q, policies, U):
    Z = set().union(*(p["ties"] for p in policies))
    out = {}
    count = 0
    S = set(U)
    for B in sorted(Z):
        V = [(j, m) for j, m in enumerate(U) if (m & B).bit_count() == q]
        assert all(m in S for m in MASKS.values() if (m & B).bit_count() == q)
        for i in bits(B):
            D = [(j, m) for j, m in V if m >> i & 1]
            assert D
            # The rightmost symbol -1 means do nothing.
            out.setdefault(mask(j for j, m in D), [q, B, i, -1])
            count += 1
            for y in bits(ALL ^ B):
                z = mask(j for j, m in D if not m >> y & 1)
                if z:
                    out.setdefault(z, [q, B, i, y])
                    count += 1
    return out, count


def cover(C, U):
    def hit(known):
        J = mask(i for i, t in enumerate(U) if t in known)
        E = [t for t in C if not t & J]
        menus = hitting(E)
        return [
            len(E),
            len(narrow(E)),
            menus[0].bit_count(),
            len(menus),
            list(bits(menus[0])),
        ]

    return [hit(set(k)) for k in ([], LIST, MASKS.values())]


def run(times, inputs):
    p = get("returnflats", inputs)
    U = p["catalogue"]
    C = {}
    stats = []
    for q, R in enumerate(p["front"], 1):
        a, n = rows(q, R, U)
        C.update(a)
        stats.append([q, n, cover(a, U)])
    global_rows = cover(C, U)
    unions = hitting(C)
    needed = reduce(or_, unions)
    witness = []
    used = 0
    for v in narrow(C):
        if not v & used:
            used |= v
            witness.append([C[v], list(bits(v))])
    assert len(witness) == unions[0].bit_count()
    common = [i for i in bits(needed) if all(b >> i & 1 for b in unions)]
    forced = [i for i in bits(needed) if (1 << i) in C]
    assert common == forced
    assert all(any((b & U[k]).bit_count() < 3 for k in forced) for b in TABLE["banks"])
    cert = set(bits(needed))
    for group in [global_rows, *[t[-1] for t in stats]]:
        for row in group:
            cert.update(row[-1])
    return {
        "by_q": stats,
        "all": global_rows,
        "minimal": [list(bits(b)) for b in unions],
        "forced": forced,
        "disjoint": witness,
        "normals": [[i, *realize(TABLE["systems"], U[i])] for i in sorted(cert)],
    }
