"""Rooted return tests, including the first four missed even lengths."""

from fractions import Fraction as Q

from composition.sixtytwo.atc import kernel, walk

from ._write import emit


def mul(a, b, n):
    return [sum(a[i] * b[k - i] for i in range(k + 1)) for k in range(n)]


def ratio(h, s, n):
    def sub(a, b, f=1):
        return [x - f * y for x, y in zip(a, b)]

    def shift(a):
        return [Q(0)] + a[:-1]

    prev = [Q(0)] * n
    p = [Q(1)] + prev[:-1]
    for _ in range(h):
        prev, p = p, sub(p, shift(prev))
    q = sub(p, shift(prev))
    a = sub(mul(q, q, n), shift(mul(p, p, n)), s)
    b = sub(q, shift(prev), s)
    den = mul(a, b, n)
    out = []
    for i in range(n):
        out.append(s * p[i] - sum(den[j] * out[i - j] for j in range(1, i + 1)))
    return out


def grade(h, r):
    expected = ratio(h, r * r, 4)
    for k in range(h + 5):
        d = walk(h, 2 * k, 1, r) - walk(h, 2 * k, 0, r)
        assert d == (expected[k - h - 1] if k > h else 0)
    if h:
        assert expected[1] == r * r * (2 * h + 1 + 2 * r * r)
    return list(map(str, expected))


def descent(d, r):
    g = kernel(d + 2, r)
    gs = kernel(1 + d // 2, r * r)
    for a in range(len(gs)):
        for b in range(len(gs)):
            x = gs[a][b]
            if min(a, b) > 0:
                x += r * r * gs[a - 1][b - 1]
            assert x == g[2 * a][2 * b]
    return [str(g[2 * i][2 * i]) for i in range(len(gs))]


def run():
    return {
        str(r): {
            "h0_to_8": [grade(h, r) for h in range(9)],
            "even_diagonal": descent(13, r),
        }
        for r in [Q(1, 2), Q(1, 3)]
    }


if __name__ == "__main__":
    emit(run)
