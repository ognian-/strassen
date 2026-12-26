"""Every disjoint pair, weighted demand counts, and constructive deletion certificates."""

from collections import Counter

from ..fiftythree._expiry import WINDOWS
from ..fortyseven.common import get
from ._clauses import (
    Table,
    catalog,
    combine,
    contains,
    deletes,
    expand,
    pack_words,
    populations,
    recover,
)
from .common import old


def run(times, inputs):
    A = catalog(get("rangebook", inputs))
    V = get("rangevalid", inputs)
    I = get("overlap", inputs)
    valid = set(V["valid"])
    rows = [tuple(map(tuple, w)) for w, K in I["permissions"]]
    cost = [tuple(e for e, j in K) for w, K in I["permissions"]]
    T = Table()
    C, E = populations(rows, 30)
    assert sum(C.values()) == 1112529
    parts = []
    real = []
    for w in rows:
        L = [j for j, r in enumerate(A) if r[1] == w]
        parts.append(combine(T, [A[j][0] for j in L]))
        real.append(combine(T, [A[j][0] for j in L if j in valid]))
    signatures = {}
    cases = []
    number = Counter()
    bills = Counter()
    for M, freq in sorted(C.items()):
        JS = list(expand(M))
        x = y = 0
        for j in JS:
            x |= parts[j]
            y |= real[j]
            if y == T.T:
                break
        assert x == y
        family = signatures.setdefault(x, len(signatures))
        number[family] += freq
        price = tuple(map(min, zip(*(cost[j] for j in JS))))
        bills[family, price] += freq
        cases.append([E[M], freq, family, price])
    families = []
    for x, family in signatures.items():
        low, high = T.extremal(x)
        log = list(deletes(low, high))
        # Named requests within a single equivalent pair multiply a minimal
        # failure by two and a maximal success by one.
        n = sum(1 << ((f >> 7) & 1023).bit_count() for f in low)
        detail = sum(f.bit_count() << ((f >> 7) & 1023).bit_count() for f in low)
        assert not low or all(0 <= q < 65536 for q in log)
        stats = sorted((p, n) for (a, p), n in bills.items() if a == family)
        row = {
            "permissions": number[family],
            "prices": stats,
            "named": T.price_count(x),
            "lengths": [len(high), len(low), len(log), n, detail],
            "accept": pack_words(high, 3),
            "conflicts": pack_words(low, 3),
            "deletions": pack_words(log, 2),
        }
        assert recover(row, T) == x
        families.append(row)
    control = []
    for (a, b), m in zip(WINDOWS, old("boxes"), strict=True):
        R = []
        for r, v in enumerate(m):
            w = ((a, b, r),) if r else ()
            S = [j for j, u in enumerate(rows) if contains(w, u)]
            x = combine(T, [k for k, u, p, g in A if contains(w, u)])
            H = list(map(min, zip(*(cost[j] for j in S))))
            assert T.price_count(x) == v["named"] and H == [z[1] for z in v["bills"]]
            R.append([r, signatures[x], T.price_count(x), H])
        control.append([[a, b], R])
    return {"classes": families, "patterns": cases, "controls": control}
