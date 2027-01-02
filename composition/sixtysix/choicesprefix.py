"""Reopen the first five failed subtrees at depths eight and seven."""

from functools import cache
from pathlib import Path

from ..sixtyfive.choicesrecut import bookbounds, games, instance, past
from ._write import emit


def run():
    (_, _B, _W, _), (_, A, V, T) = list(games())[:2]
    base = next(
        bookbounds.unpack(v.split()[-1])
        for v in Path(bookbounds.__file__)
        .with_name("_largequeries.txt")
        .read_text()
        .splitlines()
        if v.startswith("n6e ")
    )
    tests = [T, base] + [q for k, r, q, *_ in past(58, "choicesprefix")[1][1] if q]
    seeds = [b[0][0] for i, d, f, c, b in past(65, "choicesrecut")["trials"] if d == 9]
    rows, n = instance(V, A)
    allx = (1 << len(rows)) - 1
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
        if visits > 40000:
            raise OverflowError
        if any(not x & ~b for b in columns):
            return -1
        if not t or t == 1 and h:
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

    results = []
    for d in (8, 7):
        for j, (tab, node) in enumerate(zip(tests, seeds, strict=True)):
            parent = {
                v: (i, moves[k] if side else ~moves[k])
                for i, (k, a, b) in enumerate(tab)
                if k >= 0
                for side, v in enumerate([a, b])
            }
            path = []
            while node:
                node, q = parent[node]
                path.insert(0, q)
            assert len(path) == 9
            x = h = allx
            for b in path[:d]:
                x, h = (x & b) | h, h & b
            visits = 0
            tail.cache_clear()
            try:
                t = tail(x, h, 12 - d)
            except OverflowError:
                t = "unfinished"
            results.append([d, j, x, h, t, visits])
            print(d, j, t is None, t == "unfinished", visits, flush=True)
    return results


if __name__ == "__main__":
    emit(run)
