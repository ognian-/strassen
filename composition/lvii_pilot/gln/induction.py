"""Valuation-free integral intertwiners and signed return products."""

from itertools import product
from math import gcd, lcm, prod


def permutation(lengths):
    i = 0
    p = []
    for h in lengths:
        assert h > 0
        p.extend(range(i + 1, i + h))
        p.append(i)
        i += h
    return tuple(p)


def metrics(r, lengths):
    assert sum(lengths) == len(r)
    p = permutation(lengths)
    b = tuple(1 - x + r[p.index(i)] for i, x in enumerate(r))
    assert min(b) >= 0
    y = tuple(r)
    scores = []
    for _ in range(lcm(*lengths)):
        scores.append(sum(max(0, x - z) for x, z in zip(y, r)))
        y = tuple(y[j] for j in p)
    S = i = 0
    for h in lengths:
        z = sorted(r[i : i + h])[h // 2]
        S += sum(abs(x - z) for x in r[i : i + h])
        i += h
    assert max(scores) <= S
    return b, scores, S


def integral(D, r, lengths):
    """Check all columns of the two intertwiners and the primitive lower bounds."""
    assert min(D) > 0
    p = permutation(lengths)
    prev = tuple(p.index(i) for i in range(len(p)))
    b, scores, S = metrics(r, lengths)
    L = len(scores)
    # Positivity of D lets us normalize the diagonal by orbit gcds.
    RR = []
    g = 0
    for h in lengths:
        shift = min(r[g : g + h])
        RR.extend(x - shift for x in r[g : g + h])
        g += h

    def step(w):
        return tuple(w[i] for i in prev)

    def val(w, e):
        return prod(x**t for x, t in zip(w, e))

    def orbit(w):
        for _ in range(L):
            yield w
            w = step(w)

    def diag(w):
        return val(w, RR) // gcd(*(val(u, RR) for u in orbit(w)))

    B = lcm(*D) // gcd(*D)
    joint = B ** max(scores)
    lower = upper = 1
    traces = [0] * L
    size = [0, 0]
    for w in product(D, repeat=len(p)):
        f = diag(w)
        upper = lcm(upper, f)
        assert not joint % f
        t = prod(w)
        v = step(w)
        u = val(v, b)
        assert t * f == diag(v) * u
        assert (joint // f) * u == (joint // diag(v)) * t
        size[0] += t % 2
        size[1] += u % 2
        # The lower bound uses the content ideal on each scalar-return space.
        num = den = 1
        for j in range(L):
            num *= t
            den *= val(v, b)
            lower = lcm(lower, num // gcd(num, den))
            if v == w and len(set(D)) == len(D):
                assert num == den
                traces[j] += den
            v = step(v)
        assert den == num
    assert lower == upper == joint
    if len(set(D)) == len(D):
        for j in range(1, L + 1):
            formula = prod(
                sum(z ** (h * j // gcd(h, j)) for z in D) ** gcd(h, j) for h in lengths
            )
            assert formula == traces[j - 1]
    # Build the sitewise inverse by clearing each diagonal separately.
    lo = 0
    raw = []
    for h in lengths:
        z = sorted(r[lo : lo + h])[h // 2]
        raw.extend(x - z for x in r[lo : lo + h])
        lo += h
    powers = [
        tuple((v**x if x >= 0 else (lcm(*D) // v) ** (-x)) for v in D) for x in raw
    ]
    assert prod(lcm(*M) // gcd(*M) for M in powers) == B**S
    return {
        "r": r,
        "cycles": lengths,
        "rates": b,
        "scores": scores,
        "joint": joint,
        "sitewise": B**S,
        "ranks_mod_two": size,
        "positive_traces": traces if len(set(D)) == len(D) else None,
    }


def signed_trace(weights, odd, p, graded=True):
    """p sends slot i to p[i]. Each row of weights acts after the shift."""
    assert len(weights) == len(p) and all(len(row) == len(odd) for row in weights)
    total = 0
    for w in product(range(len(odd)), repeat=len(p)):
        if any(w[i] != w[j] for i, j in enumerate(p)):
            continue
        O = [i for i, x in enumerate(w) if odd[x]]
        inv = sum(p[i] > p[j] for i in O for j in O if i < j)
        total += (-1) ** (len(O) + graded * inv) * prod(
            row[x] for row, x in zip(weights, w)
        )
    return total


def run():
    cycles = [[h] for h in range(2, 8)]
    cost = [integral([2, 1], list(range(h)), [h]) for (h,) in cycles]
    assert [v["joint"] for v in cost] == [2 ** (h * h // 4) for (h,) in cycles]
    assert cost[0]["ranks_mod_two"] == [1, 2]
    all_sites = [
        integral([2, 1], (1, 1, 0, 1, 0, 0), [6]),
        integral([2, 1], (0, 1, 0, 1, 2, 3), [2, 4]),
        integral([3, 5, 6], (0, 1, -1, 0), [4]),
        integral([4, 2, 2, 1], (0, 1, 2), [3]),
    ]
    assert [(z["joint"], z["sitewise"]) for z in all_sites[:2]] == [(4, 8), (16, 32)]
    odd = []
    for h in [3, 7, 11, 19, 23, 31, 43, 47, 59, 67, 71, 79, 83, 103]:
        squares = {i * i % h for i in range(1, h)}
        _b, f, s = metrics([int(i in squares) for i in range(h)], [h])
        assert all(w == (h + 1) // 4 for w in f[1:]) and 2 * s == h - 1
        odd.append([h, max(f), s])
    sign = [signed_trace([[1, 1]] * 2, [0, 1], [1, 0], v) for v in (True, False)]
    assert sign == [0, 2]
    return {
        "concentrated": cost,
        "other_profiles": all_sites,
        "square_residues_h_K_S": odd,
        "swap_graded_and_plain": sign,
    }
