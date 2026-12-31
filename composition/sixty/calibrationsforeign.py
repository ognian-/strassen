"""Exact one-column replacements in one ten-row patch, over the residue field."""

import argparse
import json
from collections import Counter
from functools import cache
from itertools import combinations, permutations, product
from pathlib import Path

from ..fiftynine.ninetransfer import old


def replacement(skip=False):
    C = old(58, "calibrations_decoder")["overlap"]["columns"]

    def dot(u, v):
        return sum(a * b for a, b in zip(u, v, strict=True)) % 3

    def V(S):
        return [int(i in S) for i in range(10)]

    dual = [V([i, i + 1]) for i in range(4)]
    dual.extend(V(S) for S in ((0, 5, 6), (0, 5, 7), (0, 5, 8), (0, 6, 9)))
    dual.extend([V(range(5)), V([0, 5, 6, 7, 8, 9])])
    inverse = [[x % 3 for x in c] for c in C]
    for j in (8, 9):
        x = V([4 if j == 8 else 9])
        for i in range(8):
            w = dot(x, dual[i])
            x = [(a - w * b) % 3 for a, b in zip(x, C[i], strict=True)]
        inverse.append(x)
    assert all(
        dot(x, y) == (i == j) for i, x in enumerate(inverse) for j, y in enumerate(dual)
    )
    answers = []
    for i in range(8):

        def terms(j, i=i):
            P = []
            for w in product(range(3), repeat=3):
                x = [
                    (int(j != i) * a + w[0] * b + w[1] * c + w[2] * d) % 3
                    for a, b, c, d in zip(
                        dual[j], dual[i], dual[8], dual[9], strict=True
                    )
                ]
                if 0 < sum(map(bool, x)) <= 3:
                    P.append((w, sum(1 << l for l, a in enumerate(x) if a)))
            return P

        T = [terms(j) for j in range(8)]
        valid = []
        for w in product(range(3), repeat=3):
            if w == (0, 0, 0):
                continue

            def permitted(j, i=i, T=T, w=w):
                if skip and i >= 4 and j < 4:
                    return [0]

                def enough(q):
                    avoid = 1023
                    for a, m in T[j]:
                        if dot(w, a) == q:
                            avoid &= m
                    return not avoid

                if i == j:
                    return [w[0]] if enough(1) else []
                return [h for h in range(3) if enough(-h % 3)]

            for Y in product(*(permitted(j) for j in range(8))):
                U = (*Y, *w[1:])
                x = [dot(s, U) for s in zip(*inverse, strict=True)]
                if skip or x.count(0):
                    valid.append([list(U), x])
        answers.append(valid)
    return answers


def normalize(t):
    x = next(a % 3 for a in t if a % 3)
    return tuple((a * x) % 3 for a in t)


def shortcasts():
    # Build all 4-tuples by testing the dual and inverting five-by-five maps.
    def invert(M):
        D = [list(v) + [int(i == j) for j in range(len(M))] for i, v in enumerate(M)]
        for i in range(len(M)):
            pivot = next((h for h in range(i, len(M)) if D[h][i]), None)
            if pivot is None:
                return
            D[pivot], D[i] = D[i], D[pivot]
            D[i] = [(x * D[i][i]) % 3 for x in D[i]]
            for j in range(len(M)):
                if j != i:
                    D[j] = [
                        (x - D[j][i] * y) % 3 for x, y in zip(D[j], D[i], strict=True)
                    ]
        return [v[len(M) :] for v in D]

    G = {}
    total = 0
    for A in combinations(combinations(range(5), 2), 4):
        M = [[int(i in edge) for i in range(5)] for edge in A] + [[1] * 5]
        T = invert(M)
        if not T:
            continue
        for sign in product((1, 2), repeat=4):
            rows = [
                [(x * w) % 3 for x in row] for row, w in zip(T, (1, *sign), strict=True)
            ]
            for j, c in product(range(5), (1, 2)):
                B = tuple(
                    normalize([row[i] for row in rows] + [c * rows[j][i]])
                    for i in range(4)
                )
                if any(sum(map(bool, x[:5])) + 5 * bool(x[5]) > 9 for x in B):
                    continue
                total += 1
                for x in B:
                    G.setdefault(frozenset(B) - {x}, set()).add(x)

    C = old(58, "calibrations_decoder")["overlap"]["columns"]
    H = tuple(normalize(z[:6]) for z in C[:4])
    trajectories = []

    def extend(steps, B):
        if len(steps) >= 3:
            trajectories.append(B + steps)
        if len(steps) == 4:
            return
        i = len(steps)
        for x in sorted(G[frozenset(B[i + 1 :] + steps)]):
            if x != B[i]:
                extend((*steps, x), B)

    for B in permutations(H):
        extend((), B)
    return total, sorted(trajectories)


def projected(C):
    # All one-to-three reads up to sign. Each successful coefficient may be
    # divided by itself. A lost row must be avoidable.
    Z = [0] * len(C)
    erased = [0] * 10
    seq = 0
    for d in (1, 2, 3):
        for cols in combinations(range(10), d):
            for signs in product((1, -1), repeat=d - 1):
                f = 1 << seq
                seq += 1
                for i in cols:
                    erased[i] |= f
                for j, v in enumerate(C):
                    if (
                        v[cols[0]]
                        + sum(v[i] * s for i, s in zip(cols[1:], signs, strict=True))
                    ) % 3:
                        Z[j] |= f
    total = (1 << seq) - 1

    @cache
    def silence(U):
        if not U:
            return total
        b = U & -U
        return silence(U - b) & ~Z[b.bit_length() - 1]

    @cache
    def enough(U):
        T = U
        while T:
            b = T & -T
            read = silence(U - b) & Z[b.bit_length() - 1]
            if not read or any((read & ~e) == 0 for e in erased):
                return False
            T -= b
        return True

    return enough


def impose(R):
    count, A = shortcasts()
    print("bases", count, Counter(map(len, A)), flush=True)
    C = old(58, "calibrations_decoder")["overlap"]["columns"]
    banks = {k: [t for t in A if len(t) == k] for k in (7, 8)}
    tests = {
        k: [projected([(*v, *([v[5]] * 4)) for v in x] + C[4:]) for x in G]
        for k, G in banks.items()
    }
    demands = R["supersets"]

    @cache
    def legal(k, m):
        return sum(1 << j for j, f in enumerate(tests[k]) if f(m))

    def groups(U):
        return [i for i in range(32) if U >> i & 1]

    @cache
    def schemes(core):
        old = groups(core)
        e = sum(x <= 15 for x in old)
        if e not in (3, 4):
            return
        for extra in combinations(old[e:], 4 - e):
            short = old[:e] + list(extra) + [x + 16 for x in old[:e]]
            k = len(short)
            D = [x for x in old[e:] if x not in extra]
            for cols in permutations(D):
                letters = short + list(cols)
                menu = (1 << len(banks[k])) - 1
                for V in demands:
                    m = sum(1 << j for j, r in enumerate(letters) if V >> r & 1)
                    if m.bit_count() > 8:
                        menu = 0
                        break
                    menu &= legal(k, m)
                    if not menu:
                        break
                if menu:
                    j = (menu & -menu).bit_length() - 1
                    return [letters, j]

    hist = Counter()
    viable = []
    U = sum(1 << j for j in range(9, 25))
    for record in R["records"]:
        if record[1] != -1:
            continue
        x = record[0]
        if (x & 65535).bit_count() not in (3, 4):
            hist["short"] += 1
            continue
        p, q = schemes(x), schemes(x ^ U)
        hist["both" if p and q else "one" if p or q else "none"] += 1
        if p and q:
            viable.append([x, p, q])
    print("placement", hist, flush=True)
    return {"count": count, "trajectories": banks, "hist": dict(hist), "viable": viable}


def run():

    out = replacement()
    T = [sorted([y for y, x in G]) for G in replacement(True)[4:]]
    for i, G in enumerate(T):
        assert len(G) == 6 and all(
            not y[9] and y[i + 4] and sum(map(bool, y[:8])) == 1 for y in G
        )
    R = json.loads(
        (
            Path(__file__).parents[2]
            / "artifacts"
            / "campaign60"
            / "calibrationsoverlap.json"
        ).read_text()
    )
    W = impose(R)
    V = {x for x, *_ in W["viable"]}
    allcases = Counter()
    for rec in R["records"]:
        if rec[1] != -1:
            continue
        x, _, a, b, *_ = rec
        other = 4294967294 ^ (a | b)
        h = 0
        y = other
        while True:
            z = a | y
            if all(
                max((j & z).bit_count(), (j & ~z).bit_count()) <= 8
                for j in R["supersets"]
            ):
                h += 1
            if not y:
                break
            y = (y - 1) & other
        allcases[h, x in V] += 1
    W["extensions"] = [[*j, n] for j, n in sorted(allcases.items())]
    W["first"] = out
    W["long"] = T
    return W


if __name__ == "__main__":
    p = argparse.ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
