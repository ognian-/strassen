"""A restored scalar reading, an extra matrix demand, and two physical returns."""

from collections import Counter, defaultdict
from itertools import permutations, product

from ..fortyseven.common import past
from ..sixty.bridgewalk import H, retained, sign_tables, type_at
from ..sixty.choicesbase import emit


def data(rows, cols):
    parent = {}

    def component(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            x = parent[x]
        return x

    agenda = {}
    for (i, j), (k, l) in product(retained(rows), retained(cols)):
        modes = (type_at(i, k), type_at(j, l))
        e = i, j, k, l
        agenda[e] = modes
        if 2 not in modes:
            x = (0, i, j, *modes)
            y = (1, k, l, *modes)
            parent[component(y)] = component(x)
    edges = defaultdict(list)
    lookup = {}
    for e, modes in agenda.items():
        i, j, k, l = e
        if modes.count(2) != 1:
            continue

        def term(h, modes=modes, e=e):
            i, j, k, l = e
            t = tuple(h if m == 2 else m for m in modes)
            return component((0, i, j, *t)), component((1, k, l, *t))

        a, b = term(1)
        if a == b:
            x, y = term(0)
            edges[a, x, y].append(e)
            lookup[e] = (a, x, y)
    return component, agenda, edges, lookup


def ranks(rows, pick):
    independent = {}
    for row in rows:
        r = [v if (pick >> i) & 1 else 0 for i, v in enumerate(row)]
        for i in range(len(r)):
            if not r[i]:
                continue
            if i not in independent:
                independent[i] = r
                break
            q = independent[i]
            r = [x * q[i] - y * r[i] for x, y in zip(r, q, strict=True)]
    return len(independent)


def scan(rows):
    # The table has four signed addresses and one signed target.
    def works(mask):
        return ranks(rows, mask) == ranks(rows, mask + 16)

    assert works(15)
    essential = [i for i in range(4) if not works(15 ^ (1 << i))]
    if essential:
        return ["unit", essential]
    pairs = [s for s in range(1, 8) if works(s) and works(15 ^ s)]
    if not pairs:
        return ["no_split", []]
    return ["split", pairs]


def addresses(e, side):
    return e[2 * side : 2 * side + 2]


def restore(event, side, agenda, values, requests):
    g = addresses(event, side)
    eq = {}
    for e, modes in agenda.items():
        if addresses(e, side) != g:
            continue
        x, y = values[0][e[:2]], values[1][e[2:]]
        q = (
            [sum(w * H(i, j) for j, w in y) for i, _ in x]
            if not side
            else [sum(w * H(j, i) for j, w in x) for i, _ in y]
        )
        group = (modes.count(2), int(event != e), e)
        eq[group] = [*q, 4 * requests[e]]
    prev = None
    prefix = []
    tests = []
    for (mode, _, e), r in sorted(eq.items()):
        if ranks([*prefix, r], 31) == len(prefix):
            continue
        prefix.append(r)
        state = scan(prefix)
        tests.append([mode, e, r, state])
        if state[0] != "split":
            break
        prev = state
    return [side, g, tests, prev]


def board(raw):
    R, C, cycle = raw
    component, agenda, edges, lookup = data(R, C)
    v, w = map(tuple, cycle)
    a, x, y = lookup[v]
    assert lookup[w] == (a, y, x)
    assert x != y
    if a == x:
        x, y, v, w = y, x, w, v
    assert a != x
    # All measured channels are +1 except one connected class at -1.
    labels = sign_tables()
    weights = [{}, {}]
    for side, mask in enumerate([R, C]):
        for i, j in retained(mask):
            addresses = []
            for p, q in product(range(2), repeat=2):
                u = labels[side][i][p]
                t = labels[side][j][q]
                price = sum(
                    (-1) ** (p * r + q * s + int(component((side, i, j, r, s)) == x))
                    for r, s in product(range(2), repeat=2)
                )
                addresses.append((16 * u + t, price))
            weights[side][i, j] = addresses
    requests = {}
    errors = Counter()
    for e, channels in agenda.items():
        i, j, k, l = e
        z = sum(
            c * d * H(p, q) for p, c in weights[0][i, j] for q, d in weights[1][k, l]
        )
        assert z % 16 == 0
        requests[e] = z // 16
        if z != 16:
            errors[channels.count(2), z // 16] += 1
    assert requests[v] == 1 and requests[w] == -1
    assert all(r[0] != 0 for r in errors)
    constraints = []
    for (d, b, c), L in list(edges.items()):
        if b > c:
            continue
        if b == c:
            constraints.append([L, L, len(L)])
        elif (d, c, b) in edges:
            M = edges[d, c, b]
            constraints.append([L, M, min(len(L), len(M))])
    inspections = [restore(w, s, agenda, weights, requests) for s in (0, 1)]
    return {
        "masks": [R, C],
        "cycle": [v, w],
        "negative": x,
        "changes": sorted(errors.items()),
        "obstructions": constraints,
        "tests": inspections,
        "groups": [
            [[i, j, [v for u, v in V]] for (i, j), V in W.items()] for W in weights
        ],
    }


def physical():
    # Keep one-hot indicator values. Test all four input reversals of Z.
    Z = [[-1, 1], [-1, -1]]

    def settle(contacts):
        def identifiable(s, blur):
            seen = {}
            for (p, q), target in contacts:
                for i, j in [(p, q), (q, p)] if blur else [(p, q)]:
                    k = tuple(
                        Z[i ^ (t // 2)][j ^ (1 ^ (t % 2))]
                        for t in range(4)
                        if s >> t & 1
                    )
                    if seen.setdefault(k, target) != target:
                        return False
            return True

        return [[s for s in range(16) if identifiable(s, b)] for b in (False, True)]

    rows = []
    for _, rates, actions, _ in past(61, "choicesquotes")["actions"]:
        bits = [(int(u == 92), int(v == 116)) for u, v in actions]
        assert rates == [rates[0] + int(x or y) for x, y in bits]
        assert bits == list(product(range(2), repeat=2))
        rows.append(
            [
                rates,
                settle(list(zip(bits, rates, strict=True))),
                settle([(s, s) for s in bits]),
            ]
        )
    tests = []
    banks = past(60, "choicesstops")["calibrated"]
    for i, j in permutations(range(4), 2):
        here = [((L[i][1], L[j][1]), sign) for _, sign, _, L in banks]
        tests.append(
            [
                (3, 4, 6, 7)[i],
                (3, 4, 6, 7)[j],
                sorted(Counter(here).items()),
                settle(here),
            ]
        )
    return {"scripts": rows, "loops": tests}


def run():
    cycles = past(60, "bridgewalk")["cycles"]
    return {"masks": list(map(board, cycles)), **physical()}


if __name__ == "__main__":
    emit(run)
