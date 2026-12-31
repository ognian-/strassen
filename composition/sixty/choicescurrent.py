"""One internal loss on an actual current section, down to coefficient parity."""

from collections import Counter
from itertools import permutations, product
from math import comb, factorial

from ..fiftyeight.choicesmark import activate
from ..fiftynine.jacobichiral import jets
from .choicesbase import emit


def intervals(p):
    for i in range(p):
        for j in range(i, p):
            yield i, j


def term(w, powers):
    """Undifferentiated n-2 current coefficient. Only one contraction survives."""
    head = [i for i, a in enumerate(powers) if a < 0]
    if len(head) != 1 or sum(powers) != -2:
        return 0
    k = head[0]
    m = -powers[k] - 2
    if m < 0:
        return 0
    support = [i for i, a in enumerate(powers) if a]
    coef = (-1) ** m * factorial(m + 1)
    for i, a in enumerate(powers):
        if i != k:
            coef //= factorial(a)
    return coef * sum(
        i <= min(support)
        and j >= max(support)
        and max(range(i, j + 1), key=w.__getitem__) == k
        for i, j in intervals(len(w))
    )


def jet(w, L, powers):
    # L is a word of zero-based first gaps of the two-gap losses.
    total = 0
    a = list(powers)
    for pick in product(*[(i, i + 1) for i in L]):
        for i in pick:
            a[i] -= 1
        total += term(w, a)
        for i in pick:
            a[i] += 1
    return total


def tree(w):
    if not w:
        return ()
    i = w.index(max(w))
    return tree(w[:i]), tree(w[i + 1 :])


def pilot(w):
    p = len(w)

    def read(g, loss=(), q=0, shift=1):
        a = [0] * p
        a[g] = -2 - q
        a[shift] += len(loss)
        if q:
            a[2] += q
        return jet(w, loss, a)

    v = tuple(read(i) for i in range(p))
    assert sum(v) == comb(p + 1, 2)
    for i, j in intervals(p):
        size = j - i + 1
        root = max(w[i : j + 1])
        assert (sum(v[i : j + 1]) == comb(size + 1, 2)) == (
            (not i or w[i - 1] > root) and (j + 1 == p or w[j + 1] > root)
        )
    expected = w[0] < w[1]
    obs = []
    for loss in [(), (0,), (1,), (0, 0), (0, 1), (1, 1)]:
        k = loss.count(0)
        x = read(0, loss)
        assert x == 1 + (1, -1, 0)[k] * (v[0] - 1)
        if k < 2:
            assert (x == 1) == expected
        panel = None
        if len(loss) <= 1:
            additional = read(0, loss, 2)
            assert additional % 2 == (3 * max(v[0] - 2, 0)) % 2
            assert expected == (bool(x % 2) and not additional % 2)
            panel = []
            for g in range(p):
                s = read(g, loss, shift=g)
                panel.append(s if s else read(g, loss))
            assert panel == list(v)
        obs.append([loss, x, panel])
    return v, obs


def run():
    branches = []
    short = []
    for n in range(4, 8):
        chambers = {}
        hist = Counter()
        for w in permutations(range(n - 1)):
            treecode = tree(w)
            v, obs = pilot(w)
            assert chambers.setdefault(v, treecode) == treecode
            r = w[0] < w[1]
            hist[v[0], r] += 1
            if n == 4:
                short.append([w, v, r, obs])
        assert len(chambers) == comb(2 * n - 2, n - 1) // n
        branches.append(
            [
                n,
                factorial(n - 1),
                len(chambers),
                [[*k, t] for k, t in sorted(hist.items())],
            ]
        )
    gate = activate()
    responses = []
    for j in range(6):
        X = {}
        for w, v, g, obs in short:
            loss, x, _ = obs[j]
            X.setdefault(x, set()).add(g)
        known = all(len(s) == 1 for s in X.values())
        responses.append(
            [
                loss,
                sorted([x, sorted(s)] for x, s in X.items()),
                gate["activated" if known else "fixed"][0],
                gate["fixed"][0],
            ]
        )
    assert [r[2] for r in responses] == [524, 524, 524, 536, 524, 524]
    return {
        "branches": branches,
        "four": short,
        "activation": gate,
        "prices": responses,
        "three": jets()["prices"],
    }


if __name__ == "__main__":
    emit(run)
