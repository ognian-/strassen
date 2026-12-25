"""Literal three-set ledgers on all four matchings, including the worst actual path."""

from collections import Counter
from fractions import Fraction as F
from functools import cache
from itertools import combinations, product
from math import lcm

from ..fortyseven.common import get
from .resale import value


def legal(H, P, anchor):
    book = {}
    for Q in combinations(range(15), 2):
        ST = set(P) & set(Q)
        if not ST or anchor is not None and anchor not in ST:
            continue

        def bill(A, B, M):
            if tuple(A) == tuple(B):
                return 0
            return M[next(iter(set(A) - set(B)))][next(iter(set(B) - set(A)))]

        first = bill(P, Q, H["early"])
        allrows = []
        for i, (_, served) in enumerate(H["served"]):
            choices = []
            for R, W in served[1]:
                S = ST.intersection(R)
                if not S or anchor is not None and anchor not in S:
                    continue
                assert len(W) == 13 and len({j for _, j, _ in W}) == 13
                risk = next(iter(set(P) - S), None)
                choices.append((bill(Q, R, H["late"][i % 2]), risk, tuple(R)))
            allrows.append(choices)
        book[Q] = (first, allrows)
    return book


def assess(H, P, books, t, s, w, second):
    m = lcm(t.denominator, s.denominator)
    u, v = int(t * m), int(s * m)

    @cache
    def cell(anchor, G):
        records = []
        for Q, (k, A) in books[anchor].items():
            options = []
            for i in G:
                L = []
                for b, r, R in A[i]:
                    if (
                        second == "once"
                        and k * b
                        or second == "noreturn"
                        and k * b
                        and R == P
                    ):
                        continue
                    d = w[r] if r is not None else 0
                    L.append((m * b + u * k + v * d, R, k, b, r, d))
                if not L:
                    break
                options.append(min(L))
            else:
                # The last matching dominates the weaker target-1 demand.
                if 3 in G and 1 in G:
                    options[G.index(1)] = options[G.index(3)]
                assert len({z[1] for z in options}) <= 2
                records.append((max(z[0] for z in options), Q, options))
        return min(records, default=None)

    def fixed(G, anchor):
        out = [cell(anchor, tuple(C)) for C in G]
        if all(out):
            return max(r[0] for r in out), anchor if anchor is not None else -1, out

    results = []
    for _name, G in H["groups"]:
        locked = min((z for x in P if (z := fixed(G, x))), default=None)
        any_name = fixed(G, None)
        assert locked and any_name
        assert locked[0] >= any_name[0]
        results.append([locked, any_name])
    for lock in (0, 1):
        for j in range(4):
            q = results[j][1 - lock]
            if j in (1, 3):
                assert results[0][1 - lock][0] == q[0]
            if second != "noreturn":
                assert F(q[0], m) == value(
                    H, P, t, s, w, lock, j == 2, second == "twice"
                )
            for g, r in zip(H["groups"][j][1], q[-1]):
                for i, (fee, R, k, b, risk, d) in zip(g, r[2]):
                    assert fee == k * u + b * m + v * d
                    assert set(H["requirements"][i]) <= set(R)
                    assert (risk is None) == (P == r[1] == R)
    cell.cache_clear()
    return results, m


def run(times, inputs):
    H = get("offers", inputs)
    w2 = get("resale", inputs)["two_registers"]
    refused = []
    samples = []
    counts = Counter()
    changed = {}
    for P in combinations(range(15), 2):
        books = {x: legal(H, P, x) for x in [*P, None]}
        if not set(P) & {2, 5}:
            assert not any(A[-1] for _, A in books[None].values())
            refused.append(P)
            continue
        for t, s, l in product(
            [F(0), F(1, 9), F(1, 3), F(1, 2), F(2, 3), F(11, 13), F(1), F(2)],
            [F(0), F(1, 2), F(2), F(3)],
            range(2),
        ):
            W = w2 if l else H["w"]
            output = {}
            for sec in ["once", "noreturn", "twice"]:
                output[sec], m = assess(H, P, books, t, s, W, sec)
                counts["assessments"] += 1
                counts["paths"] += sum(
                    len(cell[-1])
                    for row in output[sec]
                    for choice in row
                    for cell in choice[-1]
                )
            for i in range(4):
                for k in range(2):
                    a, b, c = (row[i][k][0] for row in output.values())
                    assert a >= b >= c
                    counts["return"] += int(b > c)
                    counts["sale"] += int(a > c)
                    if b > c:
                        changed.setdefault(
                            "return",
                            [P, str(t), str(s), l, i, k, m, output["twice"][i][k]],
                        )
                x, y = output["twice"][i]
                if x[0] > y[0]:
                    counts["lock"] += 1
                    changed.setdefault("lock", [P, str(t), str(s), l, i, m, x, y])
            if (t, s, l) == (F(1, 2), F(1, 2), 1):
                samples.append([P, m, output["twice"]])
    return {"refused": refused, "counts": counts, "changed": changed, "half": samples}
