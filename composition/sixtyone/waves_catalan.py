"""Unknown drift versus a common signed decoder on three Catalan populations."""

import argparse
import json
from math import gcd
from pathlib import Path

import numpy as np
from gmpy2 import mpq, mpz

from composition.fiftyeight.calibrations_joint import past, receiver
from composition.fiftyfive._oddminor import inverse
from composition.sixty.planar_receiver import adjugate


def margins(G, H, k):
    for sign in (-1, 1):
        ordered = sorted(
            (mpq(sign * b, a), i)
            for i, (a, b) in enumerate(zip(G, H, strict=True))
            if sign * a * b > 0
        )
        for t in range(len(ordered) + 1 - k):
            a = ordered[t][0]
            b = ordered[t + k - 1][0]
            radius = (b - a) / (a + b)
            s = [i for _, i in ordered[t : t + k]]
            assert 0 < radius < 1
            yield radius, s


def brief(M):
    peak = max(range(len(M)), key=lambda i: abs(M[i]))
    return [int(peak), int(abs(M[peak])), int(sum(map(abs, M))), sum(v != 0 for v in M)]


def board(p, earlier):
    U, active = receiver(p)
    n = len(active)
    A = U[active]
    meta = past(57, "binthree")[str(p)]["anchors"]
    added = meta["entrants"]
    d = mpz(past(56, "binpairs")[str(p)]["physical"]["determinant"])
    h = earlier["bound"]
    V = inverse(A)
    G, H = adjugate(A, V, U[added], d, h)
    G += [-d, mpz(0)]
    H += [mpz(0), -d]
    cost = past(58, "calibrations_joint")[p - 6]["indices"]
    pairs = sorted(margins(G, H, 2))
    t, S = min(margins(G, H, 3))
    u, s = pairs[0]
    assert 0 < u < pairs[1][0] and u < t
    assert min(min(s), min(S)) >= 0 and max(max(s), max(S)) < n
    i, j = s
    C = G[i] * H[j] - G[j] * H[i]
    assert C % d == 0
    rho = int(abs(C // d)) // gcd(cost[i], cost[j])
    assert abs(C) == rho * d * gcd(cost[i], cost[j])

    def repair(a, b):
        values = []
        for g, l in zip(G, H, strict=True):
            z, r = divmod(rho * (a * g + b * l), C)
            assert not r
            values.append(z)
        return values

    R = repair(-H[j], G[j])
    T = repair(H[i], -G[i])
    assert (R[i], T[i], R[j], T[j]) == (-rho, 0, 0, -rho)
    R[i] = T[j] = mpz(0)
    clients = adjugate(A, V, np.eye(n, dtype=np.int64)[[0, -1]], d, h)
    bills = []
    for y in clients:
        X = []
        for a0, (z, r, t0) in enumerate(zip(y + [0, 0], R, T, strict=True)):
            if a0 in (i, j):
                z = 0
            q, v = divmod(rho * z + y[i] * r + y[j] * t0, d)
            assert not v
            X.append(q)
        assert not X[i] and not X[j]
        bills.append(brief(X))

    forced = []
    for radius, edge in pairs:
        if radius >= t:
            break
        a, b = edge
        det = abs(G[a] * H[b] - G[b] * H[a])
        pr, r = divmod(det, d * gcd(cost[a], cost[b]))
        assert not r
        forced.append([int(radius * (1 << 50)), a, b, int(pr.bit_length())])

    def digit(r):
        return next(b for b in range(1, 100) if r * (1 << b) > 1)

    threshold = digit(u)
    return {
        "dimension": n,
        "first": s,
        "triple": S,
        "first drift": [int(u.numerator), int(u.denominator)],
        "triple drift": [int(t.numerator), int(t.denominator)],
        "single g": [cost[i], cost[j]],
        "common": rho,
        "drift digits to avoid pair or triple": [threshold, digit(t)],
        "forced before triple at prev digit": sum(
            a * (1 << (threshold - 1)) <= 1 and a < t for a, _ in pairs
        ),
        "raw": list(map(brief, (R, T))),
        "client 0 and last": bills,
        "events [delta*2^50,i,j,denom bits]": forced,
    }


def run():
    old = past(60, "planar")
    return [board(p, old[p - 6]) for p in (6, 7, 8)]


if __name__ == "__main__":
    cmd = argparse.ArgumentParser()
    cmd.add_argument("--out", type=Path, required=True)
    cmd.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
