"""A stored one in an unused destination. No execution of an absent output."""

from collections import Counter
from functools import cache

from ._armbook import Repairs, indices, sources


def run(times, inputs):
    p = Repairs()

    @cache
    def branch(force, w, Y):
        return p.variants(force, w, Y & p.relevant)

    # The per-split unions retain even branches dominated on the clean install.
    tables = {}
    rows = []
    deltas = {}
    for i, I in enumerate(sources()):
        force, w, Y, live = p.source(I)
        tags = {t for t, V, R in I}
        dormant = p.pack(a for a in p.addresses if a[0] in tags) & ~live
        F = branch(force, w, Y)
        cost = p.book(force, w, Y)
        branch_id = tables.setdefault(
            tuple((j, tuple(sorted(v.items()))) for j, v in sorted(F.items())),
            len(tables),
        )
        blocks = {}
        for f in [0, 1]:
            clean = [min(map(int.bit_count, r), default=None) for r in cost[f]]
            # If no installed extension can use this dormant bit, clearing
            # it is a compulsory edit where the address is sealed.
            rates = Counter()
            for e in indices(dormant):
                if not f and not (p.prefix >> e & 1):
                    rates[(0,) * 28] |= 1 << e
                    continue
                t, j = p.p.where[p.addresses[e]]
                vals = [int(d is not None) for d in clean]
                if t == 4 and not force:
                    # Compare all settings using this extra split and paying
                    # the cost outside the newly available incoming bit.
                    for D, n in F[j].items():
                        price = (D & ~(1 << e) & (-1 if f else p.prefix)).bit_count()
                        for b in range(n - 1010, 28):
                            vals[b] = min(vals[b], price - clean[b])
                assert set(vals) <= {-1, 0, 1}
                rates[tuple(vals)] |= 1 << e
            assert sum(rates.values()) == dormant
            blocks[f] = [
                [deltas.setdefault(v, len(deltas)), list(indices(Z))]
                for v, Z in sorted(rates.items())
            ]
        rows.append([branch_id, dormant.bit_count(), blocks[0], blocks[1]])
    return {
        "branches": [
            [[j, [[list(indices(M)), n] for M, n in U]] for j, U in K] for K in tables
        ],
        "deltas": list(deltas),
        "sources": rows,
    }
