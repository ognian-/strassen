"""Partial second bit on a protected sender. Replay the paid operation."""

from functools import cache
from itertools import combinations
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ._gates import evaluate, extend, products, vectors
from .hasse import census
from .rereads import MESSAGES, channel, sender_books


def solve(V, F, T, G, budget):
    A = {x ^ (b * F): [i, b] for i, x in enumerate(V) for b in (0, 1)}
    D = {x & T: q for x, q in A.items()}
    if T in A and G in D:
        return [], A[T], D[G]
    if budget == 0:
        return
    rem, Z = products(V, F)
    if budget == 1 and T not in A:
        Z = {r: z for r, z in Z.items() if r == rem(T)}
    for i, j, x in Z.values():
        u = solve(extend(V, x), F, T, G, budget - 1)
        if u:
            plan, q, r = u
            return [[i, j], *plan], q, r


def choose(m, U):
    return sum((m >> j & 1) << i for i, j in enumerate(U))


def search(book):
    frontier = []
    attempts = []
    cap = 3
    for k in range(1, 7):
        for U in combinations(range(6), k):
            seq = [choose(m, U) for m in MESSAGES]
            if len(set(zip(seq, book))) != len(set(seq)):
                continue
            if k >= 6:
                # The sixth original bit is 1 + the sum of the others.
                break
            V = vectors(seq, k)
            F = (1 << len(seq)) - 1
            T = sum((c != "0") << i for i, c in enumerate(book))
            G = sum((c == "2") << i for i, c in enumerate(book))
            attempts.append([U, cap])
            for n in range(cap + 1):
                u = solve(V, F, T, G, n)
                if u:
                    p, q, r = u
                    assert len(p) == n
                    for x, c in zip(seq, book, strict=True):
                        assert evaluate(x, k, p, q) == (c != "0")
                        assert c == "0" or evaluate(x, k, p, r) == (c == "2")
                    if frontier and len(frontier[-1][0]) == k:
                        frontier.pop()
                    frontier.append([U, *u])
                    cap = n - 1
                    break
    assert frontier and len(attempts[0][0]) == len(frontier[0][0])
    return attempts, frontier


def run(times, inputs):
    log = []
    for s, b in sender_books():
        acc = []
        for m, c in zip(MESSAGES, b, strict=True):
            bits = "".join(str(m >> int(i) & 1) for i in s)
            path = [0]
            for digit in bits:
                path.append((2 * path[-1] + int(digit)) % 9)
            # Width three, one short leading group with a known phase.
            alt = 0
            blocks = []
            for j in (0, 2, 5, 8):
                v = int(bits[j : j + (2 if j == 0 else 3)], 2)
                alt = (v - alt) % 9
                blocks.append(alt)
            assert path[-1] == alt == int(bits, 2) % 9
            if s == "01122303324":
                assert c == ("2" if alt == 4 else "1" if alt in (0, 2) else "0")
            acc.append([m, path, blocks, path[-1], c])
        log.append([s, b, *search(b), acc])
    return {"books": log, "obstructions": obstructions()}


def admissible(m, adj, depth, lie, edges):
    # Relaxed leaf test permits choosing a new long colour each time
    # the same message is reached. A failure is still conclusive.
    pairs = [
        (1 << j) | (1 << MESSAGES.index(x))
        for j, u in enumerate(MESSAGES)
        if m >> j & 1 == 0
        for x in adj[u]
        if x > u
    ]
    masks = [sum((u >> j & 1) << i for i, u in enumerate(MESSAGES)) for j in range(6)]

    @cache
    def visit(a, b, h):
        w = a | b
        if w & m == w or not w & m and (not edges or all(w & e != e for e in pairs)):
            return True
        if not h or a and h == 1:
            return False
        return any(
            visit(a & z, b & z | a & ~z, h - 1) and visit(a & ~z, b & ~z | a & z, h - 1)
            for z in masks
            if w & z and w & ~z
        )

    F = 2**20 - 1
    ok = visit(F, 0, depth) if lie else visit(0, F, depth)
    count = visit.cache_info().currsize
    visit.cache_clear()
    return int(ok), count


def obstructions():
    with TemporaryDirectory() as td:
        path = Path(td) / "short"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                Path(__file__).with_name("shortclasses.cpp"),
                "-o",
                path,
            ]
        )
        txt = check_output([path])
    out = []
    F = 2**20 - 1
    affine = {v ^ c for v in vectors(MESSAGES, 6) for c in (0, F)}
    for s, sizes in census(txt.decode().splitlines()[:-1]).items():
        g = channel(s)[2]
        for n, options in sizes.items():
            for m in options:
                supports = [
                    S
                    for S in range(64)
                    if len({u & S for u in MESSAGES})
                    == len({(u & S, m >> j & 1) for j, u in enumerate(MESSAGES)})
                ]
                k = min(S.bit_count() for S in supports)
                tests = [
                    admissible(m, g, *r) for r in ((3, 0, 0), (7, 1, 0), (7, 1, 1))
                ]
                assert k == 4 and m not in affine
                assert [z[0] for z in tests] == [0, int(n == 9), 0]
                out.append(
                    [s, m, n, [S for S in supports if S.bit_count() == k], tests]
                )
    assert len(out) == 76
    return out
