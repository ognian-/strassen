"""Minimum changes erasing a seventh-degree difference on a fixed three-cycle."""

from functools import cache
from itertools import combinations, permutations
from math import lcm

from sympy import Matrix
from sympy.matrices.normalforms import hermite_normal_form

from ..fiftythree._rings import (
    derivative,
    diff,
    forget,
    inverse,
    material,
    parts,
    template,
    total,
    trace,
)
from .steminvariants import coordinates

NAMES = 6
# One low digit encodes the permutation. Signed digits above it use
# radix 1024, enough even for the longest concatenated comparisons below.
LOW = 1023


def pack(v):
    assert max(map(abs, v)) < 512
    return sum(int(x) << (10 * (j + 1)) for j, x in enumerate(v))


def example():
    return material((1, 2, 0), [(5,), (6,), ()], True)


def incidence():
    x, y = example()
    D = parts(x)[0]
    assert D == parts(y)[0]
    target = forget(diff(x, y, 7))
    A = template(True)[0]
    assert target == total((6, A))
    U = trace(D, D)
    moves = {
        (i, j): forget(derivative(U, i, j)) for i, j in permutations(range(NAMES), 2)
    }
    assert max(abs(t) for v in moves.values() for t in coordinates(v)) <= 12
    return moves, target, A


def generators(moves, target, A, pure):
    pairs = list(combinations(range(NAMES), 2)) if pure else list(moves)
    full = [
        total((1, moves[i, j]), (1, moves[j, i])) if pure else moves[i, j]
        for i, j in pairs
    ]
    H = hermite_normal_form(Matrix(list(map(coordinates, full))).T)
    period = lcm(*(x.q for x in H.gauss_jordan_solve(Matrix(coordinates(A)))[0]))
    changes = sorted(
        (s * pack(coordinates(V)), (i, j, s))
        for (i, j), V in zip(pairs, full, strict=True)
        for s in (-1, 1)
    )
    value = pack(coordinates(target))
    layers = [{0: (1, ())}]
    seen = {0}
    while value not in seen:
        new = {}
        assert len(layers) <= 7
        for u, (n, path) in layers[-1].items():
            for d, move in changes:
                v = u + d
                if v in seen:
                    continue
                q = (*path, move)
                c, t = new.get(v, (0, q))
                new[v] = (n + c, min(t, q))
        seen.update(new)
        layers.append(new)
    count, path = layers[-1][value]
    assert total(*[(s, full[pairs.index((i, j))]) for i, j, s in path]) == target
    return {
        "period": period,
        "levels": list(map(len, layers)),
        "count": count,
        "steps": path,
    }


def changes(moves):
    orders = list(permutations(range(NAMES)))
    ids = {w: j for j, w in enumerate(orders)}
    shifts = {p: pack(coordinates(v)) for p, v in moves.items()}
    T = []
    for j, w in enumerate(orders):
        row = []
        for i in range(NAMES - 1):
            a, b = w[i : i + 2]
            k = ids[(*w[:i], b, a, *w[i + 2 :])]
            row.extend((shifts[a, b] + k - j, -shifts[b, a] + k - j))
        T.append(row)
    for j, row in enumerate(T):
        assert all(
            delta + T[(j + delta) & LOW][a ^ 1] == 0 for a, delta in enumerate(row)
        )
    return T


def layers(T, initial, limit):
    levels = [initial]
    seen = initial.copy()
    for _ in range(limit):
        v = {x + t for x in levels[-1] for t in T[x & LOW]} - seen
        seen.update(v)
        levels.append(v)
    return levels


def backtrack(T, levels):
    @cache
    def get(d, u):
        if not d:
            assert u in levels[0]
            return 1, ()
        n = 0
        paths = []
        for k, t in enumerate(T[u & LOW]):
            if u + t in levels[d - 1]:
                a, p = get(d - 1, u + t)
                n += a
                paths.append((*p, (k // 2 + 1) * (1 if k % 2 else -1)))
        return n, min(paths)

    return get


def merge(left, right):
    a, u = left
    b, v = right
    return a * b, (*u, *inverse(v))


def paths(entries):
    data = list(entries)
    return [len(data), sum(n for n, v in data), min(v for n, v in data)]


def halfsteps(moves, target):
    T = changes(moves)
    h = pack(coordinates(target))
    F = layers(T, {0}, 9)
    from_start = backtrack(T, F)
    # A pure word gives consecutive opposite directed derivatives on
    # every pair, with the same signed multiplicity.
    pure = paths(
        merge(from_start(7, z), from_start(7, z - h)) for z in F[7] if z - h in F[7]
    )
    # Either one-sided sign can be requested. Stop at the first layer
    # where full distance nine plus the reverse layer is attainable.
    free = [{v & ~LOW for v in q} for q in F]
    assert not any(h in q or -h in q for q in free)
    B = layers(T, set(range(len(T))), 4)
    from_any = backtrack(T, B)
    single = []
    for sign, b in ((1, 2), (-1, 4)):
        assert all(z + sign * h not in F[9] for layer in B[1:b] for z in layer)
        single.append(
            paths(
                merge(from_start(9, z + sign * h), from_any(b, z))
                for z in B[b]
                if z + sign * h in F[9]
            )
        )
    # At total length d, i goes on X and d-i on Y. At the first
    # collision each of the two paths must individually be shortest.
    paired = []
    for d in range(9):
        for i in range(d + 1):
            j = d - i
            for z in sorted(t for t in free[i] if t + h in free[j]):
                l = paths(from_start(i, u) for u in F[i] if u & ~LOW == z)
                r = paths(from_start(j, u) for u in F[j] if u & ~LOW == z + h)
                paired.append([i, j, l, r])
        if paired:
            break
    assert len(paired) == 1 and paired[0][:2] == [4, 4]
    return {
        "front": list(map(len, F)),
        "reverse": list(map(len, B)),
        "pure": pure,
        "one": single,
        "two": paired,
    }


def run(times, inputs):
    moves, target, A = incidence()
    pure = generators(moves, target, A, True)
    result = halfsteps(moves, target)
    assert 2 * len(pure["steps"]) == len(result["pure"][2])
    return {
        "turns": pure,
        "based": generators(moves, target, A, False),
        "crossings": result,
        "target": coordinates(target),
    }
