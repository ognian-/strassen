"""LX. A first-movement obstruction surviving all physical parents."""

import math

from mpmath.ctx_iv import MPIntervalContext

from .walkcells import read, save


def physical():
    archive = read("calendar")["menus"]
    prefixes = {
        "1": {"X": [5, 4], "Z": [14, 13]},
        "3": {"X": [4, 5], "Y": [4, 12], "Z": [11, 12], "W": [11, 6]},
    }
    losses = dict(zip("abcdefuv", (3, 6, 10, 11, 15, 28, 9, 22), strict=True))
    for end, entry in archive.items():
        default = dict(entry["forward"])
        assert set(default) == set(range(-1, 30))
        assert all(default[t] == k for k, t in losses.items())
        for (parent, name), (word, mask) in entry["words"].items():
            assert word[:2] == prefixes[end][parent]
            letters = "uv" if name == "*" else name
            assert all(
                (mask >> (a + 1)) & 1 for a, l in default.items() if l in letters
            )
            assert set(letters) == {k for k, t in losses.items() if mask >> (t + 1) & 1}
        assert set(default.values()) == set(losses)
    assert set(archive["3"]["words"]) == {
        p + a
        for p, C in zip("XYZW", ["abcu", "bcdeu", "cdefv", "*"], strict=True)
        for a in C
    }
    menus = archive["3"]["menus"]
    actions = {t: {i for (i, _), L, _ in menus if t in L} for t in losses}
    assert set.intersection(actions["a"], actions["b"]) == {4}
    assert actions["b"] == {4, 12}
    assert set.intersection(actions["f"], actions["v"]) == {5, 11}
    assert set.intersection(actions["d"], actions["e"]) == {4, 11, 12}
    left = {"X": "abcu", "Y": "bcdeu"}
    right = {"Z": "cdefv", "W": "uv", "R": "eu"}
    projected = {}
    for (i, j), L, _ in menus:
        D = left if i in (4, 12) else right
        candidates = [p for p, t in D.items() if set(L) <= set(t)]
        assert candidates
        label = candidates[0]
        if "W" in candidates and "u" in L:
            label = "W"
        projected.setdefault(label, []).append([i, j, L])
    star = sorted({i for (i, j), L, _ in menus if "u" in L and "v" in L})
    assert star == [6, 10, 11, 13]
    assert projected["R"] == [[11, 14, "eu"], [14, 11, "eu"]]
    return {
        "first_both": star,
        "parents": projected,
        "forwarded": [len(archive[t]["forward"]) for t in ("1", "3")],
    }


def entropy(iv):
    def term(x):
        return 0 if x == 0 else x * iv.ln(x)

    def h(*values):
        total = sum(values)
        return term(total) - sum(term(x) for x in values)

    return h


def triangle(iv):
    d = iv.mpf
    eps = d("1e-9")
    h = entropy(iv)
    pairs = []
    for p, q, x, roster in [
        (".4", "0", "1", [(1, eps, eps), (2, 0, 0)]),
        (".5", ".5", "1", [(1, eps, eps), (1, d(".2"), d(".1782"))]),
        (".5", ".5", ".95", [(2, 0, 0), (1, d(".2"), d(".183"))]),
    ]:
        p, q, x = map(d, (p, q, x))
        row = []
        for a, v, y in roster:
            z = 4 - p - q
            E = (
                h(2 + p + q + 1 - x, z + x)
                - h(p, 1 - p)
                - h(q, 2 - q)
                - h(x, 1 - x)
                + h(a, q)
                + h(z - y, x + y)
                - h(y, 0 if y is v else v - y)
            )
            extra = h(v, 1 - v) - h(x, y) + h(a, 2 - a) - 2 * iv.ln(2)
            limit = math.ceil(float(iv.exp(E / 7).b) * 100000)
            assert iv.exp(E / 7) * 100000 < limit < 245060
            assert extra < 0
            row.append(limit)
        pairs.append(row)
    cost = h(eps, 7 - eps) + eps * iv.ln(5)
    assert cost < d("0.00000003")
    q = d(".1")
    B = h(1, 6) + h(2 + q, 3 - q) - h(q, 2 - q) + h(2, q)
    assert iv.exp((B - cost) / 7) > d("2.45163")
    f = iv.mpf(105) / 241
    assert (2 + q) / (5 - d(".18")) - f < d("1e-22")
    result = tangent(iv, f, q, d(".18"), d(".2"), d("1.7"), True)
    assert iv.exp((result - cost) / 7) > d("2.47330")
    return {
        "pair_limits_100000": pairs,
        "move_error_below": "3/100000000",
        "B_from_tenth": "2.45163",
        "C_through_tenth": "2.47330",
    }


def tangent(iv, p, q, y, v, lam, cap):
    h = entropy(iv)
    z = 4 - p - q
    V = (
        h(2 + p + q, z - y, 1 + y)
        - h(p, 1 - p)
        - h(q, 2 - q)
        + h(1, q)
        - h(y, 0 if y is v else v - y)
    )
    V += lam * (h(v, 1 - v) - h(1, y))
    dp = iv.ln((z - y) * p / ((2 + p + q) * (1 - p)))
    dq = iv.ln((z - y) * (1 + q) / ((2 + p + q) * (2 - q)))
    dr = iv.ln(((1 + y) / (z - y)) * (z - y - 1 + q / 2)) + lam * iv.ln(1 + y)
    dy = iv.ln((z - y) * y / ((1 + y) * (v - y))) - lam * iv.ln((1 + y) / y)
    assert dr > iv.mpf(".07")
    if cap:
        assert abs(dp) < iv.mpf("1e-21") and dq < 0 and dy > 0
        return V - abs(dp) - y * dy
    return V - abs(dp) - 2 * abs(dq) - v * abs(dy)


def exposed(iv):
    d = iv.mpf
    loss = iv.mpf(3) / 10**8
    # Lower at one nearby refinement using the small positive-v control.
    p, q, y, v, lam = map(d, (".545320", ".635960", ".166214", ".184123", "1.565377"))
    V = tangent(iv, p, q, y, v, lam, False)
    assert iv.exp((V - loss) / 7) > d("2.44822")
    # Upper for a continuum of hidden refinements. On a segment choose
    # a tangent that dominates the minimum required y.
    h = entropy(iv)
    z = 4 - p - q
    fixed = h(2 + p + q, z + 1) - h(p, 1 - p) - h(q, 2 - q) + h(1, q)
    target = 7 * iv.ln("2.44823")

    def E(t, b):
        return fixed + h(z - b, 1 + b) - h(b, 0 if b == t else t - b)

    def guess(v):
        t = float(v)
        U = -t * math.log(t) - (1 - t) * math.log(1 - t)
        l = 0
        r = t
        for i in range(40):
            y = (l + r) / 2
            if (1 + y) * math.log(1 + y) - y * math.log(y) < U:
                l = y
            else:
                r = y
        return math.ceil(10**8 * r) + 1

    assert E(d(1) / 16, d(1) / 16) < target
    y = d(guess(0.5)) / 10**8
    assert y < d(1) / 2 and h(1, y) > iv.ln(2) and E(d(1) / 2, y) < target
    cells = []

    def check(i, j):
        a, b = d(i) / 4096, d(j) / 4096
        m = (a + b) / 2
        n = guess(m)
        Y = d(n) / 10**8
        s = iv.ln((1 - m) / m) / iv.ln(1 + 1 / Y)
        assert s > 0 and s < 1 and h(1, Y) > h(m, 1 - m)

        def point(t):
            return Y + s * (t - m)

        # L''<0 and L'(m)=0, E''>=-2 on the chord.
        if (
            point(a) > 0
            and point(a) < a
            and point(b) < b
            and z - point(b) > 1
            and Y - m * (1 - m) > abs(s - 1 + 2 * m) * (b - a) / 2
            and all(E(t, point(t)) + (b - a) ** 2 / 4 < target for t in (a, b))
        ):
            cells.append([j, n])
        else:
            assert j - i >= 2
            c = (i + j) // 2
            check(i, c)
            check(c, j)

    check(256, 2048)
    return {
        "common": [".545320", ".635960", "1"],
        "base": ["2.44822", "2.44823"],
        "middle_scale": 4096,
        "ordinate_scale": 10**8,
        "middle_right_and_ordinate": cells,
        "last_ordinate": guess(0.5),
    }


def run():
    iv = MPIntervalContext()
    iv.dps = 28
    return {"physical": physical(), "triple": triangle(iv), "six": exposed(iv)}


if __name__ == "__main__":
    save(run())
