"""Forced dyadic modes and destructive cancellation at a proper odd quotient."""

from itertools import product

from ._write import emit


def signs(n, eta):
    a = [1] * n
    for i in range(4, n):
        a[i] = a[i - 4] * eta[i - 4]

    def at(j):
        return (-1) ** (j // n) * a[j % n]

    assert all(at(i) * at(i + 4) == eta[i] for i in range(n))
    return [at(i) * at(i + n // 2) for i in range(n)]


def remainder(c, N, p):
    # Phi_N is 1+X^(N/2); for odd prime p take Phi_(Np).
    u = N // 2
    q = 1 if p == 1 else p - 1
    v = u * q
    g = [1, 1] if p == 1 else [(-1) ** j for j in range(p)]
    y = c.copy()
    for i in reversed(range(v, len(y))):
        x = y[i]
        for j, h in enumerate(g):
            y[i - v + u * j] -= h * x
    return y[:v]


def gap(N, p, q):
    P = N * p
    n = P * q
    eta = [-1 if i % N < 4 else 1 for i in range(n)]
    for x in [4, 4 + N]:
        for i in [x, x + P + n // 2]:
            assert eta[i] == 1
            eta[i] = -1
    V = signs(n, eta)
    assert not any(remainder(eta, N, p))
    m = remainder(V, N, p)
    assert any(m)
    base = remainder(eta, N, 1)
    assert any(base)
    return [N, p, q, m, base]


def collapse(N, p, S):
    n = N * p
    h = n // 2
    eta = [1] * n
    # Force exact cancellation at every primitive Np mode by a
    # repeated signed half-difference. At least one flip per fibre.
    for i in range(h):
        if i % (N // 2) < 4:
            eta[i] = (-1) ** (i // (N // 2))
            eta[i + h] = -eta[i]
        else:
            eta[i] = eta[i + h] = (-1) ** ((i * i + 3 * i + S) // (S + 1))
    v = signs(n, eta)
    assert any(remainder(eta, N, 1))
    assert not any(remainder(eta, N, p)) and not any(remainder(v, N, p))
    assert all(v[i] == v[i - N] for i in range(n))
    return [N, p, S, sum(v), sum(eta)]


def mask(n):
    h = n // 2
    case = 0
    for u in range(1, n, 2):
        D = {u, -u % n, (u + h) % n, (h - u) % n}
        for j in range(2, n, 2):
            V = D & {(x + j) % n for x in D}
            for a, b in product(V, repeat=2):
                k = (b - a) % n
                if not k:
                    continue
                assert h in (j, k) and 4 not in (j, k)
                assert a % 2 == 1 and (2 * a) % 16 != 0 and (4 * a) % 16 != 0
                case += 1
    return [n, case]


def run():
    return {
        "gaps": [gap(*x) for x in [(16, 3, 3), (16, 3, 5), (16, 5, 7), (32, 5, 5)]],
        "supports": [
            collapse(n, p, s) for n, p, s in product([16, 32], [3, 5, 7], range(1, 5))
        ],
        "masks": [mask(16 * i) for i in (1, 3, 5, 7, 9, 15)],
    }


if __name__ == "__main__":
    emit(run)
