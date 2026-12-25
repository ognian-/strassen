"""Reconstruct the physical corner and registered bridge without adding moves."""

from functools import cache

from ..fortyeight.links import links
from .common import old


@cache
def instances():
    result = []
    priorities = []
    edges = old("receipts")

    def visit(orig, seed, G, mode):
        if orig is None:
            priorities.extend(mode)
        elif orig != seed:
            x, y = [(t[0], tuple(t[1]), t[2]) for t in edges[len(result)]["edge"]]
            assert x not in G[y] and y not in G[x]
            result.append((G, orig, seed, x, y, mode))

    links.run({}, None, visit)
    assert len(result) == 4 and len(priorities) == 39324
    return result, priorities
