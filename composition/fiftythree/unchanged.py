"""Vary the physical reads while keeping exactly the same subsets of candidates."""

from collections import Counter
from functools import cache

from ..fortyeight.marks import get, m
from ._warm import options, scan


def run(times, inputs):
    game = m.prepare()[1][14]
    states, bit, _ = game[0]
    seq = get("marks")[-1][1][-1][-1]
    _direct, t = scan(game, seq)
    it = iter(seq)

    def split(S, x):
        C = Counter()
        for i in S:
            C[(states[i] & x).bit_count()] |= 1 << i
        return C

    shapes = []

    def build(s, path, d):
        a = next(it)
        idx = len(shapes)
        shapes.append(None)
        if a == 0:
            shapes[idx] = (path, d, a, [], ())
        elif a == -2:
            shapes[idx] = (
                path,
                d,
                a,
                [],
                tuple(build(s, path + (-1 - k,), d) for k in range(2)),
            )
        else:
            x, _k = divmod(a, 4)
            assert t[path][2] == x
            S = [i for i in range(len(states)) if s >> i & 1]
            L = bit >> 1
            for i in S:
                L |= states[i] ^ states[S[0]]
            orig = split(S, x)
            child = {orig[q]: build(orig[q], path + (q,), d - 1) for q in sorted(orig)}
            masks = []
            for y in range(1, 1024):
                if y & ~L:
                    continue
                U = split(S, y)
                if set(U.values()) == set(child):
                    masks.append((y, tuple(child[U[q]] for q in sorted(U))))
            assert x in dict(masks)
            shapes[idx] = (path, d, a, masks, ())
        return idx

    build((1 << len(states)) - 1, (), 4)
    assert next(it, None) is None

    def solve(policy, mode, fee):
        @cache
        def visit(j, warm, cert, due, used, h):
            _path, d, a, R, D = shapes[j]

            def ways():
                if a <= 0:
                    yield 0, (0, 0, 0), a, D, (warm, cert, due, used, h)
                    return
                x, k = divmod(a, 4)
                for y, B in R:
                    if policy == "drop" and y != x and y != x & ~(bit >> 1):
                        continue
                    reset = bool(used & y)
                    if d >= 3 and reset:
                        continue
                    for v in range(4):
                        cost, q, u, f, c, r = options(
                            y, warm, cert, due, reset, d, bit, v, fee
                        )
                        if f & ~mode or cost > h:
                            continue
                        code = 4 * y + v
                        yield (
                            q.bit_count(),
                            (u, (x ^ y).bit_count(), (k ^ v).bit_count()),
                            code,
                            B,
                            (v, c, r, y if reset else used | y, h - cost),
                        )

            best = {}

            def put(A, t, score, p):
                if t <= 6 and (t not in A or score < A[t][0]):
                    A[t] = (score, p)

            for q, cost, z, B, params in ways():
                partial = {q: (cost, (z,))}
                for child in B:
                    side = visit(child, *params)
                    new = {}
                    for i, (v, l) in partial.items():
                        for count, (w, r) in side.items():
                            put(
                                new,
                                i + count,
                                tuple(x + y for x, y in zip(v, w, strict=True)),
                                l + r,
                            )
                    partial = new
                    if not new:
                        break
                for i, (v, l) in partial.items():
                    put(best, i, v, l)
            return best

        C = visit(0, 1, 0, 3, 0, 18)
        out = []
        for q in range(7):
            a = min([(x, i, v) for i, (x, v) in C.items() if i <= q], default=None)
            if a:
                score, i, word = a
                audit, _ = scan(game, word, fee)
                assert audit[0] <= 18 and audit[1] == i and audit[2] == score[0]
                out.append((score, audit, word))
            else:
                out.append(None)
        return out

    summaries = [
        (
            list(p),
            a // 4,
            len(r),
            sum((a // 4 ^ y).bit_count() == 1 for y, b in r),
            int((a // 4 & ~(bit >> 1)) in dict(r) and bool(a // 4 & (bit >> 1))),
        )
        for p, d, a, r, _ in shapes
        if a > 0
    ]
    profiles = []
    for policy in ("drop", "any"):
        for mode in (0, 1, 2, 4, 7):
            prev = None
            for fee in (0, 1, 2, 3, 4, 5, 6, 7, 8):
                out = solve(policy, mode, fee)
                sig = [q[0] if q else None for q in out]
                if sig != prev:
                    profiles.append((policy, mode, fee, out))
                    prev = sig
                if all(t is None for t in sig[:6]):
                    break
    return {"masks": summaries, "results": profiles}
