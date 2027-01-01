"""Two promoted perimeter heights. Actual disjoint moves on the third-band middle ring."""

import json
from fractions import Fraction as Q
from functools import cache
from itertools import combinations
from math import comb, gcd

from ..sixtyfour import waves_labels as old
from ..sixtythree.waves_height import angle, counts
from ._write import emit

read = old.read


def clocks():
    N = 8892
    phi = list(range(N + 1))
    mu = [1] * (N + 1)
    inv = [1] * (N + 1)
    omega = [0] * (N + 1)
    for p in range(2, N + 1):
        if phi[p] == p:
            for n in range(p, N + 1, p):
                phi[n] -= phi[n] // p
                mu[n] *= -1
                inv[n] *= 1 - p
            r = p
            while r <= N:
                for n in range(r, N + 1, r):
                    omega[n] += 1
                    if r == p * p:
                        mu[n] = 0
                r *= p
    # Incomparable height impulses whose two individual first responses
    # already vanish at the first possible mixed term.
    hits = []
    tries = 0
    for a in range(2, N + 1):
        if a * a >= N:
            break
        for b in range(a + 1, N // a + 1):
            if not b % a or mu[a] or mu[b]:
                continue
            u, v = a - phi[a], b - phi[b]
            tries += 1
            if u * inv[b] + v * inv[a] == u * v:
                hits.append([a * b, a, b, u, v, inv[a], inv[b]])
    hits.sort()
    records = []
    for n, a, b, u, v, r, s in hits:

        @cache
        def div(m):
            return [d for d in range(1, m + 1) if m % d == 0]

        def layers(j, k, n=n, a=a, b=b, u=u, v=v):
            def c(d):
                return phi[d] + j * u * (d == a) + k * v * (d == b)

            first = {}
            log = {1: Q(0)}
            for d in div(n):
                first[d] = c(d) - sum(first[z] * (d // z) for z in div(d) if z < d)
                if d > 1:
                    log[d] = (
                        c(d)
                        - sum(log[z] * omega[z] * c(d // z) for z in div(d) if z < d)
                        / omega[d]
                    )
            return first, log

        A, B, C, D = (layers(j, k) for j, k in [(0, 0), (1, 0), (0, 1), (1, 1)])
        assert all(w[0][n] == 0 for w in (A, B, C, D))
        assert D[1][n] == A[1][n] == 0 and B[1][n] == u * s and C[1][n] == v * r
        assert all(not (B[1][k] + C[1][k] - A[1][k] - D[1][k]) for k in div(n) if k < n)
        assert [len(counts(z)) // 4 for z in (a, b)] == [phi[a], phi[b]]

        # Angular control. Actual angle and monomial-indexed Pascal moments.
        def moment(i):
            return Q(1, 3 * comb(2 * i + 4, 3))

        def off(k):
            return sum(
                2 * Q(k**4 - 6 * k * k * t * t + t**4, (k * k + t * t) ** 2) ** 2 - 1
                for t in range(1, k + 1)
                if gcd(k, t) > 1
            )

        tilt = u * off(b) - v * off(a)
        det = moment(a) * moment(b + 1) - moment(a + 1) * moment(b)
        assert det > 0
        records.append(
            [
                n,
                a,
                b,
                [str(w[1][n]) for w in (A, B, C, D)],
                u * v,
                int(tilt != 0),
                str(det),
                [int(k % 2) for k in (a, b)],
            ]
        )
    assert [8892, 52, 171, 28, 63, 12, 36] in hits and angle(2) * angle(3) != angle(6)
    return {"found": hits, "trials": tries, "records": records}


def origins(r):
    panel = read("waves_labels", 64)
    origin = (2 * r - 1) ** 2
    fields = [
        json.loads(old.f.KEY.read_text())["6400"]["panels"][s]
        for s in ("zero", "translated", "next")
    ]
    Z, fee, _ = old.inputs(r, fields, origin)
    prime, _ = old.f.source.population(origin + 1, origin + 8 * r + 1)
    moves = []
    for j in range(8):
        x, y = panel["selections"][(r - 15655) * 8 + j][0][1]
        a, b = x - origin - 1, y - origin - 1
        assert prime[a] and not prime[b] and (x - y) % 720 == 0
        assert j * r + 2 <= min(a, b) <= max(a, b) < (j + 1) * r - 2
        w = []
        for k in range(2):
            u, v = Z[k, 0], Z[k, 1]
            w.append(
                float(2 * fee[a] * ((u[b - k] - v[b - k]) - (u[a - k] - v[a - k])))
            )
        moves.append([x, y, *w])
    area = []
    for i, j in combinations(range(8), 2):
        u, v = moves[i][2:]
        s, t = moves[j][2:]
        D = u * t - s * v
        err = 6e-12 * (abs(u) + abs(v) + abs(s) + abs(t) + 12e-12)
        area.append([abs(D) / err, i, j, D, err])
    best = max(area)
    if r % 2 == 0:
        assert best[0] == 0
    return {
        "positions": moves,
        "largest": best,
        "certified": sum(a[0] > 1 for a in area),
        "full": panel["movement"],
    }


def switches():
    A, B = map(tuple, read("waves_product", 62)["cuts"])
    codes = [v["codes"] for v in read("waves_exact", 61)["groups"][0]]
    assert read("waves_cut", 63)["edges"] == 116

    @cache
    def trial(x, j, k, s, t):
        y = s[x]
        z = t[y]
        return sum(
            int("1" in codes[x][u][:j] + codes[y][u][j:k] + codes[z][u][k:]) << u
            for u in range(243)
        )

    def split(t):
        return [i for i in range(243) if t >> i & 1]

    out = {}
    for x in range(8):
        for j, k in combinations(range(1, 6), 2):
            f = trial(x, j, k, A, B)
            g = trial(x, j, k, B, A)
            assert B[A[x]] != A[B[x]]
            out[x, j, k] = f ^ g
    tasks = []
    for x in range(4):
        for j, k in combinations(range(1, 6), 2):
            for d in (0, 1):
                pairs = [
                    (u, v)
                    for u, v in combinations(range(1, 6), 2)
                    if abs(u - j) <= d and abs(v - k) <= d
                ]

                # Actual switched Julia population law for the two weights.
                def menus(w, x=x, pairs=pairs):
                    reads = {}
                    for index in range(243):
                        values = []
                        for s, t in ((A, B), (B, A)):
                            values.append(
                                {
                                    w * ((trial(x, u, v, s, t) >> index) & 1)
                                    + (8 - w)
                                    * ((trial(x + 4, u, v, s, t) >> index) & 1)
                                    for u, v in pairs
                                }
                            )
                        if values[0].isdisjoint(values[1]):
                            reads[index] = [sorted(h) for h in values]
                    return reads

                C, D = [menus(w) for w in (2, 5)]
                both = [
                    q
                    for q in C.keys() & D.keys()
                    if set(C[q][0] + D[q][0]).isdisjoint(C[q][1] + D[q][1])
                ]
                tasks.append(
                    [x, j, k, d, len(C), len(D), len(both), min(both, default=None)]
                )
    return {
        "holds": tasks,
        "single": [
            [x, j, k, len(split(d)), next(iter(split(d)), None)]
            for (x, j, k), d in out.items()
        ],
    }


def run():
    labels = [origins(r) for r in range(15655, 15666)]
    assert max(a["largest"][0] for a in labels) > 1
    return {"clock": clocks(), "two": labels, "physical": switches()}


if __name__ == "__main__":
    emit(run)
