"""Adaptive singleton readouts with ordered signed coefficients."""

from collections import Counter, defaultdict
from functools import cache
from itertools import permutations, product

from ..twenty.chiral import attach, bracket, control, indices, matrix


def read(weights, key):
    s, i, j = key
    if i == j:
        return 0
    k = s.bit_count()
    return (weights[i] - weights[j]) * 2 ** (k - 2) * 3 ** (len(weights) - k)


def experiment(weights):
    m = len(weights)
    keys = [(0, 0, 0)] + [(s, i, j) for s in range(1 << m) for i, j in permutations(indices(s), 2)]
    groups = defaultdict(set)
    for key in keys:
        v = read(weights, key)
        groups[v].add(key[0] if v else 0)
        for i in range(m):
            for left in (0, 1):
                w = read(weights, attach(key, i, left))
                if w * 3 != (-1) ** left * v * (3 if key[0] >> i & 1 else 2):
                    raise ArithmeticError("order")

    @cache
    def solve(states):
        if len(states) < 2:
            return (0, -1)
        options = []
        for i in range(m):
            a = tuple(s for s in states if s >> i & 1)
            if a and a != states:
                b = tuple(s for s in states if not s >> i & 1)
                options.append((1 + max(solve(a)[0], solve(b)[0]), i))
        return min(options)

    depths = Counter()
    bad = set()
    witness = None
    for v, states in groups.items():
        s = tuple(sorted(states))
        depth, i = solve(s)
        depths[depth] += 1
        if not witness or depth > witness[0]:
            witness = [depth, v, i, len(s)]
        for a, b in permutations(s, 2):
            bad.add(a ^ b)
    fixed = min((v.bit_count(), v) for v in range(1 << m) if all(v & t for t in bad))
    return dict(
        weights=weights,
        states=len(keys),
        visible=sum(map(len, groups.values())),
        readings=len(groups),
        fixed=fixed,
        adaptive=witness,
        depths=sorted(depths.items()),
    )


def replay(weights):
    n = len(weights)
    count = 0
    for i, j, k in product(range(n), repeat=3):
        data = [0] * 3
        for t in range(1 << n):
            u = t
            while u:
                a, b, c = [matrix(t, u, h) for h in (i, j, k)]
                ab = bracket(a, b)
                z = [bracket(ab, c), bracket(bracket(b, c), a), bracket(bracket(c, a), b)]
                assert not any(map(sum, zip(*z))) and not any(bracket(ab, bracket(b, c)))
                for h, v in enumerate((ab, z[0], bracket(c, ab))):
                    data[h] += sum(weights[x] for x in indices(u)) * v[1]
                count += 1
                u = (u - 1) & t
        key = (1 << i | 1 << j, i, j)
        assert data == [read(weights, p) for p in (key, attach(key, k, 0), attach(key, k, 1))]
    return count


def run(times, inputs):
    cases = []
    for m in range(3, 9):
        for w in ([2**i for i in range(m)], [5**i for i in range(m)], list(range(1, m + 1))):
            record = experiment(w)
            if m == 5:
                record["direct"] = replay(w)
            cases.append(record)
    return dict(records=cases, controls=control())
