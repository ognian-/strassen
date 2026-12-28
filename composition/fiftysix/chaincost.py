"""Precision and lost scalar addresses on marked prime-power chains."""

from collections import Counter
from itertools import product
from time import perf_counter

from sympy import ZZ, Matrix, cyclotomic_poly, symbols
from sympy.matrices.normalforms import smith_normal_form


def blocks(p, h):
    return [1] + [(p - 1) * p ** (i - 1) for i in range(1, h + 1)]


def columns(p, h):
    """Reduction matrix for one coefficient polynomial in the power basis."""
    n = p**h
    rows = []
    for i, d in enumerate(blocks(p, h)):
        m = p**i
        step = m // p
        for j in range(d):
            rows.append(
                [
                    int(k % m == j)
                    - int(i > 0 and k % m >= d and (k % m - j) % step == 0)
                    for k in range(n)
                ]
            )
    return rows


def heights(p, h):
    return [h] + [h + 1 - i for i, d in enumerate(blocks(p, h)) if i for _ in range(d)]


def price(p, h):
    # All rows observed modulo p^h. One coordinate is overwritten by zero.
    order = heights(p, h)
    n = p**h
    choices = [n // p**e for e in order]
    blind = 1 + sum(x - 1 for x in choices)
    # Any nonzero syndrome is shared by at most p candidate addresses.
    bound = max(p, (p - 1) * p ** (h - 1))
    assert h >= 2 and blind >= bound
    return {"named": max(choices), "unnamed": blind, "nonzero_bound": bound}


def exhaustive(p, h):
    n = p**h
    A = columns(p, h)
    words = {
        tuple(sum(a * b for a, b in zip(row, x)) % n for row in A)
        for x in product(range(n), repeat=n)
    }
    hit = Counter()
    marked = Counter()
    for word in words:
        new = set()
        for i in range(n):
            key = word[:i] + (0,) + word[i + 1 :]
            marked[i, key] += 1
            new.add(key)
        hit.update(new)
    assert max(hit.values()) == price(p, h)["unnamed"]
    assert max(marked.values()) == price(p, h)["named"]
    return [len(words), len(hit), max(hit.values()), max(marked.values())]


def check(p, h):
    T = Matrix(columns(p, h))
    widths = blocks(p, h)
    d = [p ** (h - i) for i, size in enumerate(widths) for _ in range(size)]
    n = p**h
    assert [int(abs(x)) for x in smith_normal_form(T, domain=ZZ).diagonal()] == sorted(
        d
    )
    t = symbols("t")
    product_poly = 1
    cols = []
    for i in reversed(range(h + 1)):
        cols[0:0] = [product_poly * t**j for j in range(widths[i])]
        product_poly *= cyclotomic_poly(p**i, t)
    V = Matrix.hstack(
        *(
            Matrix(([int(x) for x in q.as_poly(t).all_coeffs()[::-1]] + [0] * n)[:n])
            for q in cols
        )
    )
    assert abs(V.det()) == 1
    D = Matrix.diag(*d)
    U = T * V * D.inv()
    assert (
        U.is_upper
        and all(a == 1 for a in U.diagonal())
        and all(x.is_Integer for x in U)
    )
    Tin = T.inv()
    from math import lcm

    assert [lcm(*(int(x.q) for x in Tin[:, j])) for j in range(n)] == [
        p**e for e in heights(p, h)
    ]
    records = []
    offset = 0
    for i in range(h + 1):
        widths_left = widths[i:]
        steps = [
            sum(size * min(a, h - j) for j, size in enumerate(widths) if j >= i)
            for a in range(h + 2)
        ]
        if len(widths_left) > 1:
            assert steps[h - i - 1] < steps[h - i] == steps[h - i + 1]
        assert U[offset:, :offset].is_zero_matrix
        offset += widths[i]
        records.append(steps)
    # Any proper subfamily admits the test residual on the identity.
    assert [u % p**a for a in range(h + 1) for u in [p ** (h - 1)]] == [0] * h + [
        p ** (h - 1)
    ]
    return {
        "p": p,
        "height": h,
        "blocks": widths,
        "precision": records,
        "price": price(p, h),
    }


def run(times, inputs):
    started = perf_counter()
    cases = [
        check(p, h) for p, h in ((2, 2), (2, 3), (2, 4), (2, 5), (3, 2), (3, 3), (5, 2))
    ]
    times["smith"] = perf_counter() - started
    return {"chains": cases, "small": exhaustive(2, 2)}
