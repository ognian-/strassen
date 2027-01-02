"""Partial star replacements, markerless mixed menus and Fourier anchor transfer."""

from collections import Counter
from itertools import combinations, product

from ..fiftynine.addressjets import old
from ..sixtyfive.horizons_hidden import hidden
from ..sixtyfour.horizons_delay import cut, h, star, verify
from ._write import emit


def board(active):
    E = list(range(5))
    types = []
    for j in E:
        a = next(i for i in E if i != j)
        for b in E:
            if b in (j, a):
                continue
            p, q = [v for v in E if v not in (a, b, j)]
            types.append((a, p, b, q, j))
    U = [0, 4, 8, 10, 12]
    V = []
    S = []
    C = star()[1][:25]
    m = 27 + 2 * len(active)
    for t in U:
        P = types[t]
        if t in active:
            V.extend(
                cut(w >> (4 * P.index(j) + x) & 1 for j in E for x in range(4))
                for w in C
            )
        else:
            for c, sg in product([1, 2, 3], (-1, 1)):
                w = cut(
                    (h(c, x) * sg if j == P[4] else 1 if j in (P[0], P[2]) else -1) > 0
                    for j in E
                    for x in range(4)
                )
                V.extend([w] * 3)
    for j in E:
        T = []
        for c in (1, 2, 3):
            used = sum(
                (11 if c == 1 else 5)
                if t in active and types[t][4] == j
                else 1
                if t in active
                else 6
                if types[t][4] == j
                else 0
                for t in U
            )
            T.extend([c] * (m - used))
        S.append(T)
    tail = [
        cut(h(c, x) > 0 for c in row for x in range(4)) for row in zip(*S, strict=True)
    ]
    return [active, V, tail, verify(5, 2 * m, Counter(V), tail)]


def anonymous(m, e=0):
    # The variable strip ends with a fixed colour before the suffix.
    r = (m + 1 + e) // 2
    t = m + 1 + e - r
    q = r - 1 - e
    c = m - 1
    p = [3, 5, 9, 12, 10, 6]

    def row(i, v):
        return "".join(str(a >> i & 1) * n for a, n in v)

    out = []
    for j in range(3):
        a, b = [(0, 0), (2 * r + c, 1), (2 * r, 0)][j]
        end, z = [(c + 2 * t, 0), (0, 0), (2 * t, 1)][j]
        u, L = [(r, 2 * r), (t, 2 * t), (q, c)][j]
        trim = not e and not m % 2
        h = q + int(trim and j != 2)
        counts = [(h + a) // 3 for a in range(3)]
        if trim and j == 2:
            counts = [h, 0, 0]
        v = list(zip(p, counts * 2, strict=True))
        z1 = [15, 0] if j == 1 else [0, 15]
        padding = [(w, u - h if w else L - u - h) for w in z1]
        Q = [(15 * b, a)] + v + padding + [(15 * z, end)]
        last = next(w for w, n in reversed(Q) if n)
        T = {0: [5, 3, 6], 15: [3, 10, 9]}[last]
        ext = [(w, m + 1 + e - 2 * counts[p.index(w) % 3]) for w in T]
        if trim:
            if j == 2:
                ext = [(3, m - 2 * h), (5, m + 1), (9, m + 1)]
            else:
                Q = (
                    [(15 * b, a)]
                    + (
                        [(10, h - 1), (12, 1), (5, h - 1), (3, 1)]
                        if h > 1
                        else [(3, 1), (12, 1)]
                    )
                    + padding
                    + [(15 * z, end)]
                )
                ext = [(3 if h > 1 else 12, m - 1), (10 if h > 1 else 5, 3), (9, m + 1)]
                ext.append((0, 1))
        out.extend([[row(x, Q), row(x, ext)] for x in range(4)])
    first = min(
        hidden(out[i][0], out[j][0])
        for i, j in combinations(range(12), 2)
        if i // 4 != j // 4
    )
    last = min(
        hidden("".join(out[i]), "".join(out[j]))
        for i, j in combinations(range(12), 2)
        if i // 4 == j // 4
    )
    assert len({len(a) for a, b in out}) == len({len(b) for a, b in out}) == 1
    assert min(first, last) >= 2 * m + e - 1, (m, e, first, last)
    return [m, e, len(out[0][0]), len(out[0][1]), first, last]


def run():
    # The leaf form at zero has the earliest price.
    U = [0, 4, 8, 10, 12]
    data = [board(U[:k]) for k in range(6)]
    gaps = old(65, "horizons_five")["residual"]

    def covered(d, n):
        D = d + d % 2
        y = 3 * (n + d % 2) - 5 * D
        return y <= 5 and D >= 54 + 4 * y and (D - 54 - 4 * y) % 6 == 0

    rest = [(d, n) for d, n in gaps if not covered(d, n)]
    tests = [
        anonymous(m, e)
        for m in [*range(1, 11), 19, 120]
        for e in (0, 1)
        if m >= 2 or not e
    ]
    print([x[-1] for x in data], rest[-12:], tests, flush=True)
    return {"blocks": data, "remaining": rest, "loss": tests, "anchors": anchors()}


def anchors():
    from ..sixtyfive.horizons_lags import remainder

    out = []
    for N, p, q in [(16, 3, 3), (16, 3, 5), (16, 5, 7), (32, 5, 5)]:
        n = N * p * q
        eta = [-1 if i % N < 4 else 1 for i in range(n)]
        for j in (4, 4 + N):
            for i in (j, j + N * p + n // 2):
                eta[i] *= -1
        a = [1] * n
        for i in range(4, n):
            a[i] = a[i - 4] * eta[i - 4]

        def mod(k, a=a, n=n, N=N, p=p):
            return remainder(
                [a[i] * a[(i + k) % n] * (-1) ** ((i + k) // n) for i in range(n)], N, p
            )

        support = [k for k in range(N // 4, n // 2, N // 4) if any(mod(k))]
        assert any(mod(n // 2)) and not any(mod(4)) and support
        out.append([N, p, q, support, mod(support[0])])
    return out


if __name__ == "__main__":
    emit(run)
