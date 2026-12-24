"""Read-only prior evidence."""

from ..fortyseven.common import past

__all__ = ["old", "past"]


def old(name):
    return past(51, name)


def cover(family):
    """Minimum public menu. A client sees which member is to be used."""
    from functools import cache

    G = sorted(set(map(frozenset, family)), key=lambda z: (len(z), sorted(z)))

    @cache
    def solve(idx):
        if not idx:
            return ()
        return min(
            (
                (x, *s)
                for x in sorted(G[idx[0]])
                if (s := solve(tuple(j for j in idx if x not in G[j]))) is not None
            ),
            key=len,
            default=None,
        )

    return solve(tuple(range(len(G))))
