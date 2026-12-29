"""All actual two-hole observations, by intact-record and by syndrome counts."""

from collections import Counter
from itertools import combinations
from math import prod
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._erasure import mult, normal, plus, quoted
from .closing import compile_solver


def convolution(D, A, M):
    n = len(A)
    groups = []
    zero = (0,) * n
    for v in A:
        groups.append(Counter(mult(v, x, D) for x in range(1, M)))
    exact = [Counter({zero: 1})]
    for mask in range(1, 1 << n):
        i = (mask & -mask).bit_length() - 1
        H = Counter()
        for v, a in exact[mask ^ (1 << i)].items():
            for w, b in groups[i].items():
                H[plus(v, w, D)] += a * b
        assert sum(H.values()) == (M - 1) ** mask.bit_count()
        exact.append(H)
    return exact


def depth(z, p, h):
    return next((t for t in range(1, h + 1) if any(v % p**t for v in z)), 0)


def cases(p, h, a, t):
    n, M = p**h, p**t
    D, A = normal(p, h, a, t)
    exact = convolution(D, A, M)
    J = [set(V) for V in exact]
    for i in range(n):
        for s in range(1 << n):
            if s >> i & 1:
                J[s] |= J[s ^ (1 << i)]
    zero = (0,) * n
    Y = Counter()
    for B in exact:
        Y.update(B)
    legal = M**n // prod(D)
    assert len(Y) == prod(D) and set(Y.values()) == {legal}
    mx = (1 << n) - 1
    named = []
    for i, j in combinations(range(n), 2):
        u, v = 1 << i, 1 << j
        all_terms = exact[u | v] + exact[u] + exact[v] + exact[0]
        F = exact[u | v]
        # Supports are invariant under negation of the values.
        assert len(set(all_terms.values())) == 1
        named.append(
            [i, j, all_terms[zero], max((F[x] for x in J[mx ^ u ^ v]), default=0)]
        )
    hidden = [Counter(), Counter()]
    first = [Counter(), Counter()]
    worst = [(0, None), (0, None)]
    for s, B in enumerate(exact):
        if s.bit_count() > n - 2:
            continue
        zeros = [i for i in range(n) if not s >> i & 1]
        Q = Counter()
        for i, j in combinations(zeros, 2):
            Q.update(exact[(1 << i) | (1 << j)])
        T = Q.copy()
        for i in zeros:
            T.update(exact[1 << i])
        T[zero] += 1
        for z, num in B.items():
            for k, L in enumerate((T, Q)):
                e = L[z]
                if not e:
                    continue
                hidden[k][e] += num
                first[k][depth(z, p, h)] += num
                if e > worst[k][0]:
                    worst[k] = e, [s, z]
    if t == h:
        _, K, R = quoted(p, h, a)
        assert list(map(tuple, named)) == K
        if n > 4:
            assert R == [u[0] for u in worst]
    return {
        "case": [p, h, a, t],
        "legal": legal,
        "named": named,
        "hidden": [sorted(V.items()) for V in hidden],
        "earliest": [sorted(V.items()) for V in first],
        "worst": worst,
    }


def run(times, inputs):
    # Compare every count to an independent scan of legal coefficient records.
    with TemporaryDirectory() as h:
        f = compile_solver(h, "_damaged")
        lines = iter(check_output([f], text=True).splitlines())
    records = []
    for h in (2, 3):
        for a in range(h + 1):
            for t in range(1, h + 1):
                data = cases(2, h, a, t)
                _, *s = next(lines).split()
                assert list(map(int, s)) == [h, a, t, data["legal"]]
                for r in data["named"]:
                    _, *s = next(lines).split()
                    assert list(map(int, s)) == r
                for V in data["hidden"]:
                    _, *s = next(lines).split()
                    assert list(map(int, s)) == [x for y in V for x in y]
                records.append(data)
    assert not list(lines)
    return records
