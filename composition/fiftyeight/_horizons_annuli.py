"""Two slope erasures on the installed 24-list. Real stocks of two additional records."""

import json
from itertools import combinations
from math import gcd

import numpy as np

from ..fiftyseven._annular import project, table
from ..fiftyseven.horizons_geometry import BASE
from ..fiftyseven.slopebasis import SITES, bezout
from ..fiftyseven.supply import board, check_labels, labels, r0


def obstructions(t, row):
    """Sets of indices of extra rows meeting each prime obstruction, via gcd alone."""
    s = {abs(t): 0}
    assert t
    for i, x in enumerate(row):
        h = {}
        for d, mask in s.items():
            a = gcd(d, x)
            b = d // a
            while gcd(b, a) > 1:
                b //= gcd(b, a)
            if a != 1:
                h[a] = mask
            if b != 1:
                h[b] = mask | (1 << i)
        s = h
    assert all(s.values())
    return set(s.values())


def pairs(A):
    records = json.loads((BASE / "slopebasis.json").read_text())["losses"]
    options = sorted(set(A) - set(SITES))
    lost = []
    clauses = set()
    for i, R in records:
        B, h = R["basis"], R["extra"]
        D, Y = project(A, B)
        g = Y[h]
        z = Y[B[0]][0]
        c = bezout(D, g)
        new = []
        for j in options:
            p = Y[j]
            x = sum(a * b for a, b in zip(c, p, strict=True)) % D
            w = [(a - x * b) // z for a, b in zip(p, g, strict=True)]
            assert all(a * z + x * b == k for a, b, k in zip(w, g, p, strict=True))
            new.append(w + [x])
        for j, t, row in zip(B + [h], g + [-z], zip(*new, strict=True), strict=True):
            if i < j:
                assert t
                lost.append((i, j, t, list(row)))
                if abs(t) != 1:
                    clauses.update(obstructions(t, row))
    assert len(lost) == 276
    tests = sorted(
        (q for q in clauses if not any(w != q and w & q == w for w in clauses)),
        key=lambda x: (x.bit_count(), x),
    )
    cut = [
        sum((q >> i & 1) << j for j, q in enumerate(tests)) for i in range(len(options))
    ]
    # Branch on a missed clause, requiring its least chosen element, eliminating duplicate orders.
    bysize = []

    def tryset(mask, left, live):
        bysize[-1] += 1
        if not mask:
            return ()
        if not left:
            return None
        h = tests[(mask & -mask).bit_length() - 1] & live
        while h:
            bit = h & -h
            i = bit.bit_length() - 1
            h ^= bit
            live ^= bit
            w = tryset(mask & ~cut[i], left - 1, live)
            if w is not None:
                return (i, *w)

    for k in range(1, len(options) + 1):
        bysize.append(0)
        answer = tryset((1 << len(tests)) - 1, k, (1 << len(options)) - 1)
        if answer:
            assert all(gcd(d, *(row[i] for i in answer)) == 1 for _, _, d, row in lost)
            return {
                "extra": [options[i] for i in answer],
                "visits": bysize,
                "options": options,
                "clauses": tests,
                "even": sum(d % 2 == 0 for _, _, d, _ in lost),
            }


def annuli():
    S = json.loads((BASE / "supply.json").read_text())
    A, _ = table()
    v = S["diagrams"][0]["lift"]
    _, W, _o, _r, P = board(7)
    C = W[P[:, 0]]
    u = abs(C @ v)
    last = abs(C[:, -1])
    assert np.all(u >= last)
    common = u + 2 * (u > 0)
    all_ = np.maximum(u, abs(C).max(axis=1))
    other = all_ + 2 * (all_ > 0)
    margins = {}
    for key, q in S["supply"].items():
        p = np.array(q["availability"])
        margins[key] = [int((p - x).min()) for x in (abs(C @ r0()), common, other)]
    assert min(min(row[1:]) for row in margins.values()) >= 0
    witnesses = {}
    for a, c in ((7168, 1), (8192, 2)):
        buy = labels(a, c, 7, other)
        check_labels(a, c, 7, buy, other)
        witnesses[f"{a}/{c}"] = buy
    responses = {
        j: [row[-1], sum(a * b for a, b in zip(row, v, strict=True))]
        for j, row in A.items()
    }
    direct = [j for j, (a, b) in responses.items() if abs(a) == gcd(21, b) == 1]
    # Answer either of the questions after any one erased slope.
    best = []
    for n in range(2, 7):
        for menu in combinations(sorted(A), n):
            if all(
                gcd(*(abs(responses[j][0]) for j in menu if j != h))
                == gcd(21, *(responses[j][1] for j in menu if j != h))
                == 1
                for h in menu
            ):
                best = list(menu)
                break
        if best:
            break
    return {
        "responses": {str(j): v for j, v in responses.items()},
        "direct": direct,
        "short": best,
        "two": pairs(A),
        "prices": [int(common.sum()), int(other.sum())],
        "margins": margins,
        "labels": witnesses,
    }
