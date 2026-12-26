"""Which minimum-loss nested endpoints can actually be reached?"""

from functools import cache

from ..fiftythree._cut import preprocess, source, table
from ..fortyseven.common import get
from ._excess import Near, corridor
from .common import old


def active(data, p):
    A = Near(corridor(data, p, 1))
    Z = Near(corridor(data, p, 0))
    Z.front = [Z.total]
    A.front = [A.conv(Z)]
    while (u := A.image(A.front[-1])) != A.front[-1]:
        A.front.append(u)
    return A


def run(times, inputs):
    S, P = next(source())[2:]
    A, B = [active(preprocess(table(S, l)), P[9]) for l in range(2)]

    @cache
    def pairs(a, b):
        if a == 1:
            return 1
        return sum(
            pairs(u, v) for x, u in A.nodes[a] for y, v in B.nodes[b] if not y & ~x
        )

    paths = get("serialcuts", inputs)[0]["cases"][8]["sides"]
    first = get("portcuts", inputs)[0][9]["tests"]
    assert not pairs(A.front[0], B.front[0])
    rows = []
    for l, M in enumerate([A, B]):

        def count(u, l=l):
            return pairs(A.front[0], u) if l else pairs(u, B.front[0])

        n = count(M.total)
        assert not any(paths[l]["groups"][1]) and n == first[l][1]
        rows.append(
            {
                "all": M.sizes[M.total],
                "nested": n,
                "spheres": [[M.sizes[u], count(u)] for u in M.front],
            }
        )
    f = old("compiler")[0]["cases"][9]["failure"]
    assert f["blocked"] == [34, 35] and f["pairs"] == 82728
    return rows
