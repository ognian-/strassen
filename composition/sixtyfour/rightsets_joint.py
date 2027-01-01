"""Prescribing a joint marginal and then ordinary or repeated equal attendance."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..fiftyeight._rightsets_clients import active, command, lv
from ..sixtythree.rightsets_reserve import read, rules
from ._write import emit


def cell(x):
    return (x >> 2 & 1, x & 1)


def board():
    C = read("rightsets_matrix", 60)["clients"]
    masks = rules(C)
    unions = {(i, j): U for i, j, U, _ in C["losing"]}

    def costs(T, w):
        need = Counter()
        for x, t in T.items():
            need[cell(x)] += t
        row = {(1, 0): w, (0, 0): 21004 - w, (1, 1): 26720 - w, (0, 1): 4044 + w}
        assert all(t <= row[k] for k, t in need.items())
        v = []
        for pair, M in unions.items():
            price = sum(t for x, t in T.items() if not M >> x & 1)
            if pair == (1, 3):
                price += row[1, 0] - need[1, 0]
            if pair in ((3, 4), (3, 6)):
                price += row[0, 0] - need[0, 0]
            v.append(price)
        return v

    examples = []
    for w in [0, 1, 2, 2337, 2338, 10502, 20999, 21003, 21004]:
        J = {}
        for i, j in combinations(range(32), 2):
            if w == 0 and (1, 0) in (cell(i), cell(j)):
                continue
            if w == 21004 and (0, 0) in (cell(i), cell(j)):
                continue
            if i & 5 == j & 5 and (
                w == 1 and cell(i) == (1, 0) or w == 21003 and cell(i) == (0, 0)
            ):
                continue
            v = costs({i: 1, j: 1}, w)
            Q = [p for p, U in unions.items() if all(U >> k & 1 for k in (i, j))]
            if min(v) and Q:
                J.setdefault(tuple(Q), [i, j, v])
        bad = []
        if w:
            t = min(2337, w - 1)
            P = {0: 2337 - t, 4: t, 12: 1}
            v = costs(P, w)
            assert v.count(0) == 1 and v[4] == 0 and v[3] == 1
            bad = [sorted(P.items()), v]
        examples.append([w, sorted(J.items()), bad])
    return {"rules": masks, "examples": examples}


def regular(left):
    try:
        i = next(i for i, v in enumerate(left) if v)
    except StopIteration:
        yield ()
        return

    def choose(j, L):
        if not left[i]:
            for Q in regular(left):
                yield tuple(L) + Q
            return
        for k in range(j, len(left)):
            if left[k]:
                left[i] -= 1
                left[k] -= 1
                yield from choose(k, L + [(i, k)])
                left[i] += 1
                left[k] += 1

    yield from choose(i + 1, [])


def fees():
    old = read("rightsets_clients", 61)["clients"]
    teams = sorted(u for (u,) in (p for p in old if len(p) == 1))

    @cache
    def scan(R):
        ans = []
        for base in (0, 1):
            for d in range(5):
                found = []
                count = 0
                for E in regular([d] * 6):
                    H = [list(e) for e in combinations(teams, 2)] * base + [
                        [teams[a], teams[b]] for a, b in E
                    ]
                    if not H:
                        continue
                    Z = [1 << old.index(p) for p in H]
                    counts = [sum(bool(u & v) for u in Z) for v in R]
                    proj = [sum(bool(u & v) for u in set(Z)) for v in R]
                    count += 1
                    if min(counts) > min(proj):
                        found.append([min(proj), min(counts), H, proj, counts])
                if count:
                    ans.append(
                        [
                            base,
                            d + 5 * base,
                            count,
                            len(found),
                            sorted(Counter((a, b) for a, b, *_ in found).items()),
                            min(found, default=None),
                        ]
                    )
                if found:
                    break
        return ans

    return [
        [h, z, scan(tuple(R))]
        for h, z, R in read("rightsets_quotas", 62)["clients"]["competitors"]
    ]


def hidden():
    games = active()
    _, permit = lv.direct(games)
    out = []
    clients = read("rightsets_clients", 61)["clients"]
    for A in (sorted(set().union(*clients)), sorted(games)):
        for mask in (887, 1011):
            for g in (13, 15, 49, 51):
                both = [
                    [v for v in command(1) if all(permit(i, mask, u, v) for i in A)]
                    for u in (g, 63 ^ g)
                ]
                early = []
                after = []
                for good in both:
                    after.append(
                        [
                            d
                            for d in range(5)
                            if all(
                                any(v & ~(m | (3 << (2 * d))) == 0 for v in good)
                                for m in lv.stocks(3)
                            )
                        ]
                    )
                early = sorted(set.intersection(*map(set, after)))
                out.append([len(A), mask, g, both, after, early])
    conflict = {
        v: sorted(i for i in games if not permit(i, 887, 15, v))
        for v in command(1)
        if v & 63 == 0
    }
    assert conflict[128] == [172] and conflict[512] == [137]
    return out, sorted(conflict.items())


def run():
    return {"board": board(), "fees": fees(), "hidden": hidden()}


if __name__ == "__main__":
    emit(run)
