"""All dual single-index cuts and one default reverse lift for each stored shape."""

from collections import Counter

from .shapes import HOSTS, best, check, cuts, indices, restrict, size


def reverse(sh, H, d):
    # Delete last coordinate, place surviving terms back by zero-padding.
    bit = 1 << (sh[d] - 1)
    new, T = restrict(sh, H, d, (bit, bit))
    a, b, c = sh

    def embed(x, k):
        n = new[(k + 1) % 3]
        return sum(1 << ((i // n) * sh[(k + 1) % 3] + i % n) for i in indices(x))

    body = [tuple(embed(v, k) for k, v in enumerate(r)) for r in T]
    face = [
        (1 << (i * b + j), 1 << (j * c + k), 1 << (k * a + i))
        for i in range(a)
        for j in range(b)
        for k in range(c)
        if (i, j, k)[d] == sh[d] - 1
    ]
    check(sh, tuple(body + face))
    return [
        len(body),
        len(face),
        len(body + face) - len(H),
        sh[d - 1] + sh[(d + 1) % 3],
    ]


def run(times, inputs):
    data = []
    for sh, H in HOSTS.items():
        for d in range(3):
            hist = Counter()
            for xy in cuts(sh[d]):
                n, t = restrict(sh, H, d, xy)
                check(n, t)
                m = size(best(t))
                hist[len(t), m] += 1
                if len(t) != m:
                    for q in best(t):
                        check(n, q)
            ref = len(HOSTS[tuple(sorted(n))]) if min(n) > 1 else n[0] * n[1] * n[2]
            data.append(
                [
                    sh,
                    d,
                    ref,
                    reverse(sh, H, d),
                    [[a, b, c] for (a, b), c in sorted(hist.items())],
                ]
            )
            best.cache_clear()
            check.cache_clear()
            restrict.cache_clear()
    return data
