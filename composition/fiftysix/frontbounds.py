"""Combine disjoint exact frontier classes without counting overlaps twice."""

from ..fiftyfour._borrow import Routes
from ..fiftyfour._dates import read
from ..fiftythree.owners import sources
from ..fortyseven.common import get, past

REQUIRES = ("cutwitness", "fivecarry", "latepacking", "transfercuts")


def unavailable(B, g, prices):
    # On the alternate plan, every target that moves 71 is impossible
    # under the obligation. This counts additional ordinary solutions on
    # that set beyond five, using only two sufficient criteria.
    if not g:
        return 0
    long_tables = [
        (i, j, path)
        for i, j, D, path, p, c in past(54, "swaptime")[g]["swaps"]
        if len(path) > 4
    ]
    labels = prices["codes"]
    cases = []
    for token, (i, j, path) in zip(
        labels[: len(long_tables)], long_tables, strict=True
    ):
        if 71 not in (i, j):
            continue
        Q = B.P[:]
        Q[i], Q[j] = Q[j], Q[i]
        p, f, _ = read(Q, B.H, B.initial)
        cases.append((len(path), p, 95 + ord(token) - 65, 1))
    for token, (i, j, u, v, m, p, f, d, _) in zip(
        labels[len(long_tables) :], past(55, "peakdates")[g]["long"], strict=True
    ):
        if 71 in (i, j):
            cases.append((d, p, 95 + ord(token) - 65, m))
    assert sum(m for _, _, _, m in cases) == 6639
    return sum(m for d, p, q, m in cases if d > 5 and (p == q or p == 95 and q == 96))


def run(times, inputs):
    P, L = sources()
    rows = []
    C, V, W, T = [get(n, inputs) for n in REQUIRES]
    for g, F in enumerate(L):
        prices = past(55, "longdates")[g]
        reach = unavailable(Routes(P, F), g, prices)
        c, v, w, t = C[g], V[g], W[g], T[g]
        total = c["total"]
        solved = sum(m for (_, d, _, _), m in prices["fees"] if d <= 5)
        floor = sum(m for (_, d, p, q), m in prices["fees"] if d >= 5 and p == q)
        blocked = sum(m for d, m in v["distances"])
        cutoff = sum(m for (d, p), m in t["closed"] if d == 5 and p == 96)
        assert v["lost_floor"] <= blocked
        assert w["charged"][0] == 101
        assert c["examples"][0][:2] == [59, 80] and c["examples"][0][3] == 105
        same = c["both"] + v["floor"] + cutoff + 1 + reach
        plain = c["ordinary"] + floor + 1
        protected = (
            c["both"]
            + v["floor"]
            - v["lost_floor"]
            + cutoff
            + blocked
            + len(c["examples"])
        )
        assert same <= min(plain, protected) and max(plain, protected) <= total
        rows.append(
            [total, solved, floor, blocked, cutoff, reach, same, plain, protected]
        )
    return {"by_plan": rows, "totals": list(map(sum, zip(*rows, strict=True)))}
