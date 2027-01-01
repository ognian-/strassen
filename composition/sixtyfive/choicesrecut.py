"""Rebuild common and spent subtrees on the same prefix before fixing the book."""

from functools import cache
from pathlib import Path

from ..sixtyfour.choicesbook import bookbounds, books, games, replay
from ..sixtyfour.choicesheader import instance, past
from ._write import emit


def cut(V, A, tables):
    rows, n = instance(V, A)
    full = (1 << len(rows)) - 1
    moves = [
        sum(1 << l for l, (_, x) in enumerate(rows) if x >> a & 1) for a in range(28)
    ]
    columns = [
        sum(1 << l for l, (v, x) in enumerate(rows) if v >> a & 1) for a in range(n)
    ]
    visits = 0

    @cache
    def tail(x, h, t):
        nonlocal visits
        visits += 1
        if visits > 130000:
            raise OverflowError
        for a, b in enumerate(columns):
            if not x & ~b:
                return (-1, a, None)
        if t == 0 or (t == 1 and h):
            return
        for i, b in enumerate(moves):
            if not x & b or not x & ~b:
                continue
            u, v = (x & ~b) | h, (x & b) | h
            if u.bit_count() >= v.bit_count():
                p = tail(u, h & ~b, t - 1)
                if p is None:
                    continue
                q = tail(v, h & b, t - 1)
            else:
                q = tail(v, h & b, t - 1)
                if q is None:
                    continue
                p = tail(u, h & ~b, t - 1)
            if p is not None and q is not None:
                return i, p, q

    def prefix(T, depth):
        bad = []

        def rec(j, x, h, d):
            k, a, b = T[j]
            if d == depth or k < 0:
                v = tail(x, h, 12 - d)
                if v is None:
                    bad.append([j, d, x, h])
                return v
            W = moves[k]
            return (
                k,
                rec(a, (x & ~W) | h, h & ~W, d + 1),
                rec(b, (x & W) | h, h & W, d + 1),
            )

        tree = rec(0, full, full, 0)
        return tree, bad

    output = []

    def pack(q):
        k = len(output)
        i, p, r = q
        output.append([i, p, 0])
        if i >= 0:
            output[k] = [i, pack(p), pack(r)]
        return k

    attempts = []
    for depth in range(11, 2, -1):
        for i, T in enumerate(tables):
            try:
                Q, B = prefix(T, depth)
            except OverflowError:
                return attempts, [], visits
            attempts.append([i, depth, len(B), visits, B[:1]])
            if not B:
                pack(Q)
                return attempts, output, visits
    return attempts, [], visits


def run():
    (_, B, W, _), (_, A, V, T) = list(games())[:2]
    base = next(
        bookbounds.unpack(v.split()[-1])
        for v in Path(bookbounds.__file__)
        .with_name("_largequeries.txt")
        .read_text()
        .splitlines()
        if v.startswith("n6e ")
    )
    tests = [T, base] + [q for k, r, q, *_ in past(58, "choicesprefix")[1][1] if q]
    tries, nodes, v = cut(V, A, tests)
    print(v, len(nodes), [t[:4] for t in tries], flush=True)
    control = replay(
        W, B, past(62, "choicesfix")["tree"], books([7] * 14, [4] * 14, 2), 2
    )
    result = []
    if nodes:
        book = books([4, 4, 5, 5, 5, 5], [4] * 6, 3)
        result = [book, replay(V, A, nodes, book, 3)]
    return {
        "visits": v,
        "trials": tries,
        "tree": nodes,
        "proof": result,
        "control": control,
    }


if __name__ == "__main__":
    emit(run)
