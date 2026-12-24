"""Blockwise physical schedules with a two-block frontier."""

from functools import cache
from itertools import chain

from ..fiftyone.path import live
from ..fiftyone.persistent import check, children, indices, profile
from .seams import project, segments, three


def union(xs):
    k = 0
    for x in xs:
        k |= x
    return k


@cache
def sequence(T, start, end):
    @cache
    def support(x):
        return 0 if not x else T[(x & -x).bit_length() - 1] | support(x & (x - 1))

    full = (1 << len(T)) - 1

    def price(x):
        return ((start | support(full ^ x)) & (support(x) | end)).bit_count()

    def solve(x, peak, dead):
        if not x:
            return ()
        if x in dead or price(x) > peak:
            return None
        dead.add(x)
        options = {T[i]: x ^ (1 << i) for i in indices(x)}
        for w, y in sorted(options.items(), key=lambda z: (price(z[1]), z[0])):
            ans = solve(y, peak, dead)
            if ans is not None:
                return (w,) + ans
        return None

    for peak in range(max(6, price(full)), 25):
        if out := solve(full, peak, set()):
            support.cache_clear()
            return peak, out
    raise AssertionError


def costs(n, family=segments):
    S = list(family(n))
    P = tuple(sorted(chain.from_iterable(v for _, v in S)))
    assert len(P) == 40 * n and not list(children(P))
    for path in [[], [1], [2], [1, 2]]:
        sh, t = project(n, P, path)
        check(sh, t)
        assert profile(sh, t) == [[len(t)]] * 3
    rows = []
    for policy in range(3):
        U = tuple(sorted(chain.from_iterable(three(n, v)[policy][0] for _, v in S)))
        check(sh, U)
        assert not list(children(U)) and profile(sh, U) == [[len(U)]] * 3
        batches = [[] for _ in range(n)]
        for _, _, x in U:
            coords = [(j % (4 * n)) // 4 for j in indices(x)]
            assert max(coords) - min(coords) <= 1
            batches[min(coords)].append(x)
        seq = []
        keys = []
        for i, t in enumerate(batches):

            def small(x, i=i):
                return sum(
                    1 << (j % 4 + 12 * (j % (4 * n) // 4 - i) + 4 * (j // (4 * n)))
                    for j in indices(x)
                    if i <= j % (4 * n) // 4 <= i + 1
                )

            back = {small(x): x for x in t}
            key = (
                tuple(sorted(map(small, t))),
                small(union(seq)),
                small(union(chain.from_iterable(batches[i + 1 :]))),
            )
            price, w = sequence(*key)
            seq.extend(back[u] for u in w)
            keys.append([len(w), price])
        assert sorted(seq) == sorted(t[2] for t in U)
        rows.append([len(U), keys, [live(seq, k) for k in (1, 2)], seq])
    return rows


def run(times, inputs):
    logs = []
    for n in (1, 2, 3, 4, 5, 6, 7, 8, 16):
        rows = costs(n)
        a, b = (n - 1) // 2, n // 2
        expected = [29 * n + b, 28 * n + 3 * a + b, 27 * n + 3 * a + b]
        assert [r[0] for r in rows] == expected
        logs.append([n, rows])
    return {"trials": logs, "templates": guarantee()}


def guarantee(family=segments):
    from itertools import product

    rows = {}
    for n in range(1, 5):
        for i in range(n):
            for d in range(3):
                local = [
                    three(n, t)[d]
                    for (tag, j), t in family(n)
                    if j <= i < j + (2 if "2" in tag else 1)
                ]
                for blocks in product(*local):
                    before = []
                    current = []
                    for _, _, x in chain.from_iterable(blocks):
                        coords = [j % (4 * n) // 4 for j in indices(x)]
                        assert max(coords) - min(coords) <= 1
                        if min(coords) > i:
                            continue
                        m = sum(
                            1
                            << (
                                j % 4 + 12 * (j % (4 * n) // 4 - i) + 4 * (j // (4 * n))
                            )
                            for j in indices(x)
                            if i <= j % (4 * n) // 4 <= i + 1
                        )
                        if min(coords) == i:
                            current.append(m)
                        else:
                            before.append(m)
                    key = tuple(sorted(current)), union(before), 4095 << 12
                    rows[key] = sequence(*key)
    return [[*k, *v] for k, v in sorted(rows.items())]
