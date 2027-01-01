"""Complete missing rectangles from physical translated sums in both sectors."""

from collections import Counter
from itertools import combinations, pairwise, product

from ..sixtytwo.horizons_delay import hidden
from ._write import emit


def trial(n):
    rows = []
    for u, v in combinations(range(1, n // 2, 2), 2):
        bad = {u, n - u, v, n - v}
        if n % 4 == 0 and u + v == n // 2:
            continue
        sizes = Counter()
        for j in range(2, n, 2):
            end = bad & {(x + j) % n for x in bad}
            for k in range(2, n, 2):
                W = sorted(t for t in end if (t + k) % n in end)
                if not W:
                    continue
                sizes[len(W)] += 1
                assert len(W) <= 2
                if len(W) == 2:
                    assert (W[0] + W[1] - j + k) % n == 0 and j in (k, n - k)
                for terminal in (1, -1):
                    a = [
                        1 - 2 * (((i * 19 + 3) ^ (i * i + 17)) >> 3 & 1)
                        for i in range(n)
                    ]

                    def at(i, a=a, t=terminal, n=n):
                        return a[i % n] * t ** (i // n)

                    A = [at(i) * at(i + j) for i in range(n)]
                    B = [at(i) * at(i + k) for i in range(n)]
                    corr = [
                        sum(A[i] * B[(i + t) % n] for i in range(n)) for t in range(n)
                    ]
                    assert all(corr[t] == corr[W[0]] for t in W)
                    assert (
                        sum(A) * sum(B)
                        - sum(z for i, z in enumerate(corr) if i not in W)
                        == len(W) * corr[W[0]]
                    )
        rows.append([u, v, sorted(sizes.items())])
    return rows


def collision(terminal):
    def tag(a):
        u = list(a) + [terminal * a[0]]
        x = tuple(i * j for i, j in pairwise(u))
        return min(
            tuple(v * w for v in x[j:] + x[:j]) for j in range(8) for w in (-1, 1)
        )

    for a in product((-1, 1), repeat=8):
        b = tuple(
            (a[i] if i % 2 == 0 else a[(i + 2) % 8] * terminal ** ((i + 2) // 8))
            for i in range(8)
        )
        if tag(a) != tag(b):
            return [terminal, a, b]
    raise AssertionError


def run():
    return {
        "boards": [[n, trial(n)] for n in (16, 30, 32)],
        "collision": [collision(t) for t in (1, -1)],
        "paid": hidden(),
    }


if __name__ == "__main__":
    emit(run)
