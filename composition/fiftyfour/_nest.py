"""An elimination order of histories for choosing a shared replacement."""

from itertools import pairwise

from ._reserve import bits, mask


def nested(R):
    # Every active loss has one set of admissible labels.
    columns = {}
    for i, opts in R.items():
        for j in bits(opts):
            columns[j] = columns.get(j, 0) | (1 << i)
    X = mask(R)
    order = []
    while X:
        for i in bits(X):
            W = sorted((columns[j] & X for j in bits(R[i])), key=int.bit_count)
            if all(x & y == x for x, y in pairwise(W)):
                break
        else:
            return order, X
        X ^= 1 << i
        order.append(i)
    return order, 0


def greedy(R, order, fees):
    if not all(R.values()):
        return None
    cols = {j: mask(t for t, x in enumerate(order) if R[x] >> j & 1) for j in fees}
    D = dict(fees)
    prices = {}
    pick = {}
    for i in order:
        tight = min(D[j] for j in bits(R[i]))
        prices[i] = tight
        for j in bits(R[i]):
            D[j] -= tight
        pick[i] = max((j for j in bits(R[i]) if not D[j]), key=lambda j: (cols[j], -j))
    use = 0
    for i in reversed(order):
        if not R[i] & use:
            use |= 1 << pick[i]
    assert all(v & use for v in R.values())
    assert all(
        sum(prices[x] for x in order if R[x] >> j & 1) <= c for j, c in fees.items()
    )
    cost = sum(fees[j] for j in bits(use))
    assert sum(prices.values()) == cost
    return [cost, list(bits(use)), [[x, p] for x, p in prices.items() if p]]
