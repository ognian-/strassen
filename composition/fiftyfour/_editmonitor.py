"""Exhibit legal continuations asking for different readings of the retained flags."""

from functools import cache

from ..fiftythree._warm import options, scan
from ._warmplans import measure


def retentions(game, code, T):
    children = {p: [] for p in T}
    for path in T:
        if path:
            y = path[:-1]
            while y not in T:
                y = y[:-1]
            children[y].append(path)

    def visit(path, warm, cert, h, K):
        depth, _, x, reset, _initial = T[path]
        Z = []
        for k in [K[path]] if path in K else range(4):
            # Here all edits are allowed at zero surcharge. The due count
            # determines a waiver but has no effect on heat or marks.
            bill, m, _, _, nxt, _ = options(
                x, warm, cert, 0, reset, depth, game[0][1], k, 0
            )
            if bill > h:
                continue
            q = m.bit_count()
            word = (4 * x + k,)
            for y in children[path]:
                if y in K:
                    t, u = visit(y, k, nxt, h - bill, K)
                else:
                    t, u = free(y, k, nxt, h - bill)
                q += t
                word += u
                if q > 6:
                    break
            if q <= 6:
                Z.append((q, word))
        return min(Z, default=(7, ()))

    @cache
    def free(path, warm, cert, h):
        return visit(path, warm, cert, h, {})

    def complete(K):
        q, word = visit((), 1, 0, 18, K)
        if q > 6:
            return None
        it = iter(word)
        seq = tuple(next(it) if v > 0 else v for v in code)
        assert next(it, None) is None
        return seq

    return complete


def example(game, L, t, first=None):
    seen = set()
    for i, (_, _, _, _, word) in enumerate(L):
        if first is not None and word[0] >> 2 != first:
            continue
        model = tuple(k >> 2 if k > 0 else k for k in word)
        if model in seen:
            continue
        seen.add(model)
        _, T = measure(game, word)
        complete = retentions(game, word, T)
        for path, (d, U, x, b, k) in T.items():
            if d != 5 - t or x & 768:
                continue
            if first is not None and (x != 4 or tuple(path) != (0,)):
                continue
            earlier = [p for p in T if path[: len(p)] == p and p != path]
            assert len(earlier) == t - 1
            prev = earlier[-1]
            K = {p: T[p][-1] for p in earlier}
            rows = []
            for h in range(4):
                K[prev] = h
                for a in [1, 2]:
                    K[path] = a
                    W = complete(K)
                    if W is None:
                        break
                    rows.append(W)
                if len(rows) < 2 * (h + 1):
                    break
            if len(rows) < 8:
                continue
            answers = []
            for w in rows:
                P, B = scan(game, w)
                assert P[1] <= 6 and P[0] <= 18
                R = next((v[-2:] for v in P[-1] if v[0] == path), (0, 0))
                instr = [4 * B[p][2] + B[p][4] for p in earlier]
                answers.append([instr, B[path][4], P[:3], R, w])
            return [i, path, x, answers]
    return None
