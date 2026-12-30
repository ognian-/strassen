"""A sharp exhausted-supply theorem for additive prices on a unit star."""

from itertools import combinations


def star(n, q, d):
    T = frozenset(range(q))
    sites = range(n)
    U = list(map(frozenset, combinations(sites, q)))
    trials = []
    for a in range(1, q + 1):
        b = d // a
        if a * b != d or b > n - q:
            continue
        P = [(T - {i}) | {j} for i in range(a) for j in range(q, q + b)]
        legal = [u for u in U if u != T and u not in P]
        taken = {}

        def match(i, seen, taken=taken, legal=legal, P=P):
            for u in legal:
                if len(P[i] - u) != 1 or u in seen:
                    continue
                seen.add(u)
                if u not in taken or match(taken[u], seen):
                    taken[u] = i
                    return True
            return False

        for i in range(d):
            seen = set()
            if not match(i, seen):
                trials.append(
                    [a, b, len(seen), [sorted(t) for t in sorted(seen, key=sorted)]]
                )
                break
        else:
            W = sorted(taken, key=taken.get)
            center = [4] * a + [8] * (q - a) + [2] * b + [0] * (n - q - b)
            charges = [[center, sum(center[:q]) - 2]]
            # When all members of T are cheap, replacing any one by a
            # chosen outsider stays in P. Thus T never contains both
            # exclusive leaf positions while missing a common member.
            common = 6 if a == q else 8
            for p, w in zip(P, W, strict=True):
                prices = [
                    common if j in w & p else 5 if j in w else 4 if j in p else 0
                    for j in sites
                ]
                charges.append([prices, common * (q - 1) + 4])
            debts = []
            for u in U:
                e = [sum(v[j] for j in u) - c for v, c in charges]
                fails = [j for j, x in enumerate(e) if x > 0] + [
                    j + d for j in range(1, d + 1) if e[j] + e[0] >= 0
                ]
                if u == T:
                    assert fails == [0]
                elif u in P:
                    assert fails == [P.index(u) + 1 + d]
                elif u in W:
                    assert fails == [W.index(u) + 1]
                else:
                    assert not fails
                debts.append([sorted(u), fails])
            return [True, trials, a, b, charges, debts]
    return [False, trials]


def run():
    return [
        [n, q, d, star(n, q, d)]
        for n, q, d in (
            (5, 2, 4),
            (6, 2, 7),
            (7, 2, 10),
            (10, 2, 22),
            (10, 2, 15),
            (6, 3, 9),
            (7, 3, 12),
        )
    ]
