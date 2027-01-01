"""LXI. Delayed pole directories on all clean words via root charges."""

from collections import Counter
from fractions import Fraction
from functools import cache
from itertools import product

from ..fiftyfive.polechoice import J, code
from ..fiftynine.gainsieve import blocks, registers
from .calibrations import old, save


def nonroots():
    R, T = registers()
    lab = (R[0] >> 2) > (R[J] >> 2)
    X, Y = code(~lab), code(lab)

    def step(S, j):
        x, y, p = S
        z = T[j][p.count(j)]
        q = (*p, j)
        return (x & ~z, y & ~z, q), (x & z, y & z, q)

    # Common repair in the proper register coordinates, including
    # children that are pure in one invocation and mixed in another.
    top = [
        sum((int(v) >> 3 & 1) << j for j, v in enumerate(row))
        for row in zip(*R, strict=True)
    ]

    def allwords(S):
        x, y, p = S
        a, b = top[x.bit_length() - 1], top[y.bit_length() - 1]
        cand = (
            (a ^ b)
            & (a ^ top[(y & -y).bit_length() - 1])
            & (b ^ top[(x & -x).bit_length() - 1])
        )
        for j in p:
            cand |= 1 << j
        while cand:
            j = (cand & -cand).bit_length() - 1
            cand &= cand - 1
            z = T[j][p.count(j)]
            if not (x & z or y & ~z):
                yield f"1{j:06b}0001"
            elif not (y & z or x & ~z):
                yield f"1{j:06b}0100"

    def solve(M, d):
        if not any(x for x, y, p in M):
            return "01"
        if not any(y for x, y, p in M):
            return "00"
        if not d:
            return None
        if d == 1 and len(M) == 1:
            return next(allwords(M[0]), None)
        if d == 1:
            for j, L in enumerate(T):
                if all(not (x & L[p.count(j)] or y & ~L[p.count(j)]) for x, y, p in M):
                    return f"1{j:06b}0001"
                if all(not (y & L[p.count(j)] or x & ~L[p.count(j)]) for x, y, p in M):
                    return f"1{j:06b}0100"
            return None
        return slow(M, d)

    @cache
    def slow(M, d):
        W = None
        for j in range(len(T)):
            L, R = zip(*(step(S, j) for S in M), strict=True)
            a = solve(L, d - 1)
            if a and (b := solve(R, d - 1)):
                w = f"1{j:06b}" + a + b
                W = min(W or w, w, key=lambda t: (len(t), t))
                if len(W) == 11:
                    break
        return W

    def clean(S):
        x, y, p = S
        if not x or not y:
            return [(0, 0, (), 1, "00" if x else "01")]
        n = (x | y).bit_count()
        if len(p) == 3:
            words = list(allwords(S))
            return [(n, 0, (), len(words), words[0])] if words else []
        out = []
        for j in range(len(T)) if p else [0, 4]:
            L, R = step(S, j)
            if not (u := clean(L)) or not (v := clean(R)):
                continue
            lost = (x, y, L[2])
            r = solve((lost,), 3 - len(p))
            if not p:
                assert r is None
            for (a, b, F, m, s), (c, d, G, h, t) in product(u, v):
                out.append(
                    (
                        a + c + n,
                        b + d + n * bool(r),
                        ((lost,) if r else ()) + F + G,
                        m * h,
                        f"1{j:06b}" + s + t,
                    )
                )
        return out

    @cache
    def price(P, M):
        if not M:
            return P, []
        words = [solve((S,), 4 - len(S[2])) for S in M]
        best = P + sum(map(len, words)), words
        for B in blocks(tuple(range(len(M)))):
            W = [""] * len(M)
            for block in B:
                S = tuple(M[k] for k in block)
                t = solve(S, 4 - len(S[0][2]))
                if not t:
                    break
                for k in block:
                    W[k] = t
            else:
                fee = (
                    P.bit_length()
                    + P * len(set(W)).bit_length()
                    + sum(map(len, set(W)))
                )
                best = min(best, (fee, W))
        return best

    for a, b, F, m, s in clean((X, Y, ())):
        P = (len(s) - 2) // 9
        d = [tuple(S for S in F if len(S[2]) == h) for h in range(2, 4)]
        receipts = [price(P, S) for S in d]
        worst = max(x for x, _ in receipts)
        private = [len(solve((S,), 4 - len(S[2]))) for S in F]
        yield (
            (len(s), a, b, len(F), sum(private)),
            m,
            s,
            worst,
            P + max(private),
            receipts,
        )


def run():
    oldtable = old(58, "calibrations_poles")
    D = old(60, "calibrationsprograms")
    result = {}
    for k, data in oldtable.items():
        tables = [Counter(), Counter()]
        exact = Counter()
        ideal = Counter()
        cases = Counter()
        front = {}
        witness = {}
        root = 38 if k == "A" else 47

        def add(
            z,
            m,
            s,
            w,
            p,
            r,
            *,
            tables=tables,
            front=front,
            cases=cases,
            witness=witness,
        ):
            l, a, b, _t, d = z
            assert l == len(s)
            for j, fee in enumerate((l + 1 + w, l + 1 + p)):
                tables[j][fee] += m
            row = [s, a, b, d, r]
            cases[w - p] += m
            witness[w - p] = min(row, witness.get(w - p, row))
            bill = l + 1 + w
            val = -Fraction(b, a)
            front[bill] = min(front.get(bill, (val, row)), (val, row))

        for (l, a, b, t, d, Q, h), m, s in data["plans"]:
            if d < root + 11 * (t - 1):
                exact[l, a, b, t, d] += m
            else:
                assert d <= root + 11 * (t - 1) + 9 or (k == "A" and (t, d) == (2, 67))
                assert d == root + 11 * (t - 1) or t <= 4
                P = (l - 2) // 9
                add((l, a, b, t, d), m, s, P + root, P + root, [])
        if exact:
            assert k == "C"
            for z, m, s, w, p, r in nonroots():
                ideal[z] += m
                add(z, m, s, w, p, r)
        assert exact == ideal
        assert sum(tables[0].values()) == data["total"]
        assert sum(ideal.values()) + dict(D[k]["root"])[root] == data["total"]
        frontier = []
        best = 0
        for fee, (v, W) in sorted(front.items()):
            if -v > best:
                frontier.append([fee, W])
                best = -v
        result[k] = {
            "depth": sorted(tables[0].items()),
            "address": sorted(tables[1].items()),
            "loss": [[f, z, witness[f]] for f, z in sorted(cases.items())],
            "front": frontier,
            "rootless": sum(ideal.values()),
        }
    return result


if __name__ == "__main__":
    save(run())
