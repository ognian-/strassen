"""Read the distinguished component by following actual crossings through closure."""

from collections import Counter
from itertools import product

from ._markov import close, move, point, stabilize
from ._rings import diff, forget, material, parts, reading


def scenarios(common):
    s = 4 if common else 5
    yield (1, 0), [(s,), (-s,)], s, 7, True
    yield (1, 0), [(), ()], s - 1, 8, True
    yield (1, 0), [(s, s + 1), (s + 1, s)], s + 1, 8, False
    yield (1, 0), [(s, s + 1), ()], s + 1, 7, False
    t = 5 if common else 7
    yield (2, 0, 1), [(), (t,), ()], t, 7, True
    yield (2, 0, 1), [(), (t,), (t, t)], t, 7, True


def view(w, r, last, sign, kind):
    top, word = point(w, r, last)
    original = close(top, word)
    assert original[0] == [w] and original[1] == tuple(range(r + 1))
    top, word = stabilize(top, word, sign)
    m = r + 1
    if kind:
        beta = (1, 2, -1, m, -2, 3) if kind == 1 else (m, -2, 1, -2, 3)
        top, word = move(top, word, beta)
    if kind == 3:
        top, word = stabilize(top, word, -sign)
        top, word = move(top, word, (1, 2, -1))
    data = close(top, word)
    u, perm, steps = data
    assert len(u) + len(steps) == len(top) - r
    if not kind:
        assert all(t == w for t in u)
        assert len(u) == 1 + last and len(steps) == 1 - last
    return u, [top, len(word), perm, steps, list(map(len, u))]


def run(times, inputs):
    hist = Counter()
    records = []
    examples = []
    for common in (False, True):
        for p, stems, r, d, single in scenarios(common):
            x, y = material(p, stems, common)
            first = diff(x, y, d)
            assert first
            K = (0, 0, 1, 0, 1, 2, 3)
            limit = len(p) + 1 if common else 2 * len(p)

            def one(z, limit=limit):
                return {u: c for u, c in z.items() if sum(i >= limit for i in u) == 1}

            if d == 7:
                assert first == one(first)
            changed = 0
            moved = 0
            for last, sign, k in product((False, True), (-1, 1), range(4)):
                X, log = view(x, r, last, sign, k)
                Y, other = view(y, r, last, sign, k)
                assert log[0] == other[0] and log[2:4] == other[2:4]
                hist[len(log[0]) - r, len(X), len(log[3])] += 1
                for a, b in zip(X, Y, strict=True):
                    assert diff(a, b, d) == first
                    if a != x or b != y:
                        moved += 1
                for w, z, stationary in ((x, X, y), (y, Y, x)):
                    for a in z:
                        assert parts(a)[0] == parts(w)[0]
                        P = reading(a, d)
                        Q = reading(w, d)
                        if d == 8:
                            assert P == Q
                        else:
                            assert one(P) == one(Q)
                            if single:
                                assert forget(P).get(K, 0) == forget(Q).get(K, 0)
                        changed += int(P != Q)
                if (
                    k == 2
                    and sign == 1
                    and p == (1, 0)
                    and common
                    and d == 7
                    and single
                ):
                    examples.append([x, last, sign, k, log, X])
            records.append(
                [common, p, stems, r, d, len(first), len(forget(first)), moved, changed]
            )
    assert sum(x[-1] for x in records) > 0
    return {"types": sorted(hist.items()), "rows": records, "examples": examples}
