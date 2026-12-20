"""First incompatible coefficient for arbitrary congruent endpoint edits."""

import json
from collections import Counter
from itertools import combinations, product
from math import comb
from time import perf_counter

from ..campaign24 import ARCHIVE
from ..twentyfour import jets as old


def prediction(a, b, j, p, k, u, v):
    """Least failed degree, or zero for reduction of the whole normalized jet."""
    if p == 3:
        if (a + b) % 3 or (u + v) % 3 == 0:
            return 0
        if a % 3 == 0 and k > 1:
            return 0
        return j
    if (a + b) % 2:
        return 0
    if a % 2 == 0:
        if (u + v) % 2:
            return 1
        if u % 2 and bool((a - b) % 4) != (k == 1):
            return 2
        return 0
    d = (j - 1) // 2
    highest = old.theorem(a, b, j, p)[1]
    even = 3 * j - 1 - old.val(comb(j + d - 1, d), p)
    return j if (u + v) % 2 and d % 2 == 0 and even == highest else 0


def series(a, b, j):
    # Differentiate (1-(a+b)t+ab t²)^(-j) formally.
    s = [1, j * (a + b)]
    for i in range(1, j):
        q, r = divmod(
            (j + i) * (a + b) * s[i] - (2 * j + i - 1) * a * b * s[i - 1], i + 1
        )
        assert not r
        s.append(q)
    return s


def first_change(lhs, r):
    return next((i for i, (x, y) in enumerate(zip(lhs, r, strict=True)) if x != y), 0)


def compatible(a, b, j, p, k, u, v):
    q = p**k
    d = old.theorem(a, b, j, p)[-1]
    A = old.local(series(a, b, j), p, d, k)
    x, y = a + q * u, b + q * v
    s = series(x, y, j)
    assert old.profile(s, p)[-1] == d
    B = old.local(s, p, d, k + 1)
    r = first_change(A, [t % q for t in B])
    assert r == prediction(a, b, j, p, k, u, v), (a, b, j, p, k, u, v, r)
    return r, A, B


def check(row, p):
    a, b, j = row["a"], row["b"], row["j"]
    prior = row["measurements"][p - 2]
    base = series(a, b, j)
    assert base == old.inverse(a, b, j)
    assert old.profile(base, p) == prior["levels"]
    assert prior["levels"][-2:] == old.theorem(a, b, j, p)
    totals = Counter()
    examples = {}
    fixed = {}
    high = Counter()
    windows = []
    for k in (1, 2, 3, 5, 7):
        states = []
        q = p**k
        for u, v in product(range(p), repeat=2):
            style = "repeated" if u == v else "fresh"
            t, x, y = compatible(a, b, j, p, k, u, v)
            states.append(t)
            if k <= 3:
                totals[style + ("/changed" if t else "/same")] += 1
            if t:
                examples.setdefault(style, [k, u, v, t, x, y])
                fixed.setdefault((u, v), k)
                assert [z % q for z in old.forward(a, b, j)] == [
                    z % q for z in old.forward(a + q * u, b + q * v, j)
                ]
            for U, V in ((u - 3 * p, v + 5 * p), (u + p**3, v - p**2)):
                h, _, bigger = compatible(a, b, j, p, k, U, V)
                high["trial"] += 1
                high["changed"] += bool(h)
                assert h == t and [z % q for z in y] == [z % q for z in bigger]
        windows.append([k, states])
    assert totals == prior["tests"]
    assert windows[1][1] == windows[2][1] == windows[-2][1] == windows[-1][1]
    return dict(
        p=p, examples=examples, first=sorted(fixed.items()), windows=windows, high=high
    )


def reverse(records, j, p, k):
    q = p**k
    data = []
    for row in records:
        a, b = row["a"], row["b"]
        if a > b:
            continue
        d = old.theorem(a, b, j, p)[-1]
        z = old.local(series(a, b, j), p, d, k)
        f = [t % q for t in old.forward(a, b, j)]
        data.append(((a, b), d, z, f, sorted([a % q, b % q])))
    totals = Counter()
    witness = {}
    for (a, e, t, f, u), (b, h, r, g, v) in combinations(data, 2):
        if e != h or u == v:
            continue
        status = (t == r, f == g)
        totals[status] += 1
        witness.setdefault(status, [a, b, e, t, r])
    return dict(
        p=p, k=k, j=j, counts=sorted(totals.items()), examples=sorted(witness.items())
    )


def run(times, inputs):
    logs = []
    reverse_rows = []
    frozen = json.loads((ARCHIVE / "jets.json").read_text())
    for j in old.SIZES:
        t = perf_counter()
        records = [r for r in frozen if r["j"] == j]
        assert len(records) == 64
        for row in records:
            cases = [check(row, p) for p in (2, 3)]
            logs.append(dict(a=row["a"], b=row["b"], j=j, cases=cases))
        reverse_rows.extend(
            reverse(records, j, p, k) for p, k in product((2, 3), (1, 2, 3))
        )
        times[str(j)] = perf_counter() - t
    return dict(logs=logs, reverse=reverse_rows)
