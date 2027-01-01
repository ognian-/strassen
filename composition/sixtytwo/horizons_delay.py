"""Conference rows at a moving deadline and signed responses after lag removals."""

from itertools import combinations, permutations, product

import numpy as np

from ..sixtyone.horizons_prices import bound, code
from ..sixtyone.horizons_spiral import samples
from ._write import emit

C = ((0, 1, 1, 1), (-1, 0, 1, -1), (-1, -1, 0, 1), (-1, 1, -1, 0))


def menu(d, h):
    def plain(u):
        a, b = divmod(u, 2)
        return [1] * a + [2] * (a + b) + [3] * (a + b)

    N = len(plain(d))
    n = N + h
    s = max(0, N - 4 * h) + (d % 8 in (5, 6) and h == N // 4)
    if s == 0:
        assert bound(16, d) <= n
        return s, [v << (n - bound(16, d)) for v in code(16, d)]
    q = plain(d)
    use = [q.count(i) for i in range(1, 4)]
    if h == N // 4 and d % 8 in (5, 6):
        use = [4 * (d // 8) + 4, 4 * (d // 8) + 3, 4 * (d // 8) + 2 + (d % 8 == 6)]
    items = [(i, i) for i, v in enumerate(use, 1) for _ in range(v // 4)]
    pair = h > len(items)
    if pair:
        assert h == len(items) + 1
        items.remove((1, 1))
        items.remove((2, 2))
        items.remove((3, 3))
    items = items[:h]
    seq = []
    for g, x in product(range(4), repeat=2):

        def z(t, x=x):
            return (x & t).bit_count() % 2

        w = [(g & t).bit_count() % 2 for t in plain(d - 2 * h)]
        tail = use.copy()
        for i, j in items:
            w.extend([(g & t).bit_count() % 2 ^ z(j) for t in range(4)])
            tail[i - 1] -= 4
        if pair:
            # One conference block carries 6+2. The second opposite
            # allocation, when required, is encoded by changing the 6.
            for j in (2, 3):
                for i in range(4):
                    w.extend(
                        [z(1), z(1) ^ 1] if i == g else [int(C[g][i] < 0) ^ z(j)] * 2
                    )
                tail[0] -= 2
                tail[j - 1] -= 6
        assert min(tail) >= 0 and len(w) == n
        w.extend(z(i) for i, v in enumerate(tail, 1) for _ in range(v))
        assert len(w) == n + s, (d, h, use, items, len(w), n, s)
        seq.append(int("".join(map(str, w)), 2))
    return s, seq


def deadlines():
    out = []
    for d in range(7, 32):
        N = (3 * d + 1) // 2
        row = []
        for h in range(N // 4 + 2):
            s, T = menu(d, h)
            for i, j in combinations(range(16), 2):
                assert (
                    (T[i] ^ T[j]) >> (s if i // 4 != j // 4 else 0)
                ).bit_count() >= d
            row.append(s)
        out.append([d, row])
    return out


def cover(n, k):
    removed = {1, n - 1} | {i for i in range(0, n, 2) if i % k or not i}
    obs = set(range(n)) - removed
    unseen = []
    for i, j, t in combinations(range(1, n), 3):
        q = (0, i, j, t)
        if sum(q) % 2:
            continue
        if not any(
            (a - b) % n in obs and (a - c) % 2 == 0 and (b - d) % 2 == 0
            for a, b, c, d in permutations(q)
        ):
            unseen.append(q)
    assert not unseen
    return [n, k, sorted(obs)]


def hidden():
    X, Y = samples()
    out = []
    for q in [
        [(1, 1), (1, 10), (7, 11)],
        [(1, 1), (2, 5), (3, 4)],
        [(1, 4), (1, 13), (7, 3)],
        [(1, 13), (2, 9), (3, 10)],
    ]:

        def key(x, q=q):
            a = np.sort(x[:, [(i - 1) * 13 + j - 1 for i, j in q]], axis=1)
            return a // np.maximum(np.gcd.reduce(abs(a), axis=1, keepdims=True), 1)

        assert not np.any((key(X) == key(Y)).all(1))
        out.append(sorted({j for i, j in q}))
    return out


def run():
    return {
        "packing": deadlines(),
        "lags": [cover(n, k) for n, k in [(8, 4), (16, 4), (32, 4), (30, 6)]],
        "signed": hidden(),
    }


if __name__ == "__main__":
    emit(run)
