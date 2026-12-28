"""LVI. Reassign early labels and relax the identification of prefix contexts."""

import itertools
from collections import Counter
from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fiftyfive import fourthlight as lv

INF = 10**9


def blocks(g, cuts):
    """Minimum in private successor universes, including a possible idle edge."""

    @cache
    def load(x, d):
        return 1 + sum(load(y, d + 1) for y in g.next[x].values()) if d < 4 else 1

    @cache
    def solve(A, spent, d):
        if spent > 4 and len(A) == 2:
            return INF
        if d == 4:
            return 0
        C = {}
        for x, t in A:
            for j, y in g.next[x].items():
                C.setdefault(j, Counter())[y] += t
        items = list(C.values())
        groups = [[] for _ in items]
        for i, F in enumerate(items):

            def extend(H, bits, left, i=i):
                v = tuple(sorted(H.items()))
                n = sum(t * load(x, d + 1) for x, t in v)
                a = solve(v, spent, d + 1)
                b = n + solve(v, spent + 1, d + 1)
                groups[i].append((bits, a, b))
                if cuts:
                    for j in range(left, len(items)):
                        G = H + items[j]
                        if len(G) <= 2:
                            extend(G, bits | (1 << j), j + 1)

            extend(F, 1 << i, i + 1)

        @cache
        def rec(S, free):
            if not S:
                return 0
            j = (S & -S).bit_length() - 1
            q = INF
            for mask, a, b in groups[j]:
                if S & mask != mask:
                    continue
                q = min(q, b + rec(S ^ mask, free))
                if free:
                    q = min(q, a + rec(S ^ mask, False))
            return q

        return rec((1 << len(items)) - 1, True)

    result = solve(tuple((x, 1) for x in sorted(g.seed)), 0, 0)
    return [result, solve.cache_info().currsize]


def prepare(E, Z):
    rows = []
    for H, Q, N in E.rows:
        for p, q, n in zip(H.tolist(), Q.tolist(), N.tolist(), strict=True):
            rows.append([len(p) - 1, n, 12 - q, *p])
    prefix = [Z["codes"][x] for x in E.old]
    U, V = Z["dual"]
    free = sorted(set(range(128)) - set(prefix))
    assert len(set(prefix)) == 63 and prefix[0] == 0 and max(V) <= 0
    data = [
        [len(rows), Z["constant"]],
        prefix,
        *zip(free, V, strict=True),
        U,
        *rows,
        [Z["codes"][x] for x in E.old + E.new],
    ]
    return "\n".join(" ".join(map(str, row)) for row in data) + "\n"


def cycles(E, Z):
    with TemporaryDirectory() as d:
        path = Path(d) / "run"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("_relay.cpp"),
                "-o",
                path,
            ]
        )
        records = check_output([path], text=True, input=prepare(E, Z))
    out = []
    for line in records.splitlines()[:2]:
        count, path, low, priced, best, tie, *moves = map(int, line.split())
        W = {E.old[i]: x for i, x in zip(moves[::2], moves[1::2], strict=True)}
        if W:
            new = {v: Z["codes"][v] for v in E.old} | W
            assert E.solve(new, 19) == best
        out.append([count, path, low, priced, best, tie, W])
    return {"prefix": out, "cube": list(map(int, records.splitlines()[2].split()))}


def changes(E, Z):
    values = [Z["codes"][x] for x in E.old + E.new]
    data = []
    for H, Q, N in E.rows:
        for h, q, n in zip(H.tolist(), Q.tolist(), N.tolist(), strict=True):
            data.append(([values[i] for i in h], q, n))
    weights = Counter()
    for p, q, n in data:
        for i, j in itertools.pairwise(p):
            weights[min(i, j), max(i, j)] += n
    vec = {
        i: sum(n for (x, y), n in weights.items() if ((x ^ y) & i).bit_count() % 2)
        for i in range(1, 128)
    }
    basis = {}
    independent = []
    for i, fee in sorted(vec.items(), key=lambda z: z[1]):
        t = i
        while t and (j := t.bit_length()) in basis:
            t ^= basis[j]
        if t:
            basis[t.bit_length()] = t
            independent.append([i, fee])
    assert len(independent) == 7
    return independent


def run(times, inputs):
    g = lv.extend()
    constrained = blocks(g, False)
    free = blocks(g, True)
    E = lv.Extension(g)
    Z = E.solve(lv.fresh(g), 19, True)
    return {
        "lower": free,
        "forced_split": constrained,
        "basis": changes(E, Z),
        "cycles": cycles(E, Z),
    }
