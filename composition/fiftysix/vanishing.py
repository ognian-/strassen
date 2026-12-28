"""Exact sparse branch controls, in the rational polynomial ring."""

from fractions import Fraction as Q
from itertools import product


class Form(dict):
    def __init__(self, x):
        if isinstance(x, str):
            super().__init__({x: 1})
        elif isinstance(x, dict):
            super().__init__({k: t for k, t in x.items() if t})
        else:
            super().__init__({"": x} if x else {})

    def __add__(self, other):
        p = Form(other)
        for k, t in self.items():
            p[k] = p.get(k, 0) + t
        return Form(p)

    __radd__ = __add__

    def __sub__(self, other):
        return self + (-1) * other

    def __mul__(self, other):
        p = {}
        for i, k in self.items():
            for j, h in Form(other).items():
                name = "".join(sorted(i + j))
                p[name] = p.get(name, 0) + k * h
        return Form(p)

    __rmul__ = __mul__

    def __pow__(self, r):
        assert r >= 0
        y = Form(1)
        for _ in range(r):
            y = y * self
        return y

    def coeff(self, c, t=1):
        return Form({k.replace(c, ""): n for k, n in self.items() if k.count(c) == t})

    def order(self):
        def degree(z):
            return z.count("a") + z.count("y"), z.count("a")

        k = max(self, key=degree)
        return [k.count("a"), k.count("y"), self[k]]

    def terms(self):
        return sorted([k, str(v)] for k, v in self.items())


def poles():
    good = []
    # h,v are the respective orders in H',V and m is the order in M'.
    for h, v, m in product(range(5), range(2), range(2)):
        if h + v <= 2 and h + m + 2 * (h + v) >= 8:
            good.append([h, v, m])
    return good


def run(times, inputs):
    a, e, r, n, d, u, y, x, c, m = map(Form, "aernduyxcm")
    L = n + 4 * d * c
    E = 8 * d * u**8 * L
    assert all(not set(term) & set("ar") for term in E)
    assert (u**8 * (L + 4 * d * x) ** 2).coeff("x") == E
    assert (16 * a**2 * r**2 * (c + x) ** 4).coeff("x") == 64 * r**2 * a**2 * c**3
    assert not poles()
    orders = []
    for k, b, v in ((0, 1, 1), (3, -2, 5)):
        e0 = x + a + k * y
        d0 = d + b * y
        u0 = u + v * y
        low = e0**3 * (e0 + 2) * (a + 1) ** 2 + 1
        high = ((u0**4 - a * u0**2 + a) ** 2 - 1) * (n + 4 * d0 * y) ** 2 + 1
        assert low.order() == [6, 0, 1]
        assert high.order() == [0, 12, 16 * b**2 * v**8]
        # Verify the triangular substitution at the free chart u/t=0.
        al, be, ga = map(Form, "ABC")
        Y = Q(-1, v) * ga
        assert (
            (al + k * Y) - k * Y == al and (be + b * Y) - b * Y == be and -v * Y == ga
        )
        orders.append([[k, b, v], low.order(), high.order(), str(Q(-1, v))])
    budgets = []
    for p in (4, 3):
        budgets.append([p, 2 * p // 6, 4 * p // 6])
        assert 4 * p // 6 < 3
    h = u**3 * n
    tests = []
    for W in (u * r, d * r, n * r):
        H = h + 4 * d * u**2 * e + e * y * W
        K = u**2 + y**2
        term = K * H**2
        mixed = term.coeff("e").coeff("y")
        assert (
            term.coeff("e").coeff("y", 0) == 8 * d * u**7 * n
            and mixed == 2 * u**5 * n * W
        )
        bad = H.coeff("u", 0)
        tests.append([W.terms(), mixed.terms(), not bad, not bad.coeff("d", 0)])
    assert [row[2:] for row in tests] == [[True, True], [False, True], [False, False]]
    h_e = 4 * d * u**2 - Q(1, 2) * u * n * m
    assert 2 * u**2 * h * h_e + h**2 * m == 8 * d * u**7 * n
    rows = []
    for k, j in [(3, 1), (2, 1), (3, 2), (4, 3)]:
        w, U, C, J = map(Form, "wUCJ")
        X = w**j * x
        z = w**k
        P = a**2 * X**3 * (X + 2 * z)
        term, limit = {
            (3, 1): (z * U * X, U * x),
            (2, 1): (z**2 * J, J),
            (3, 2): (z**2 * C * X, C * x),
            (4, 3): (z**3 * J, J),
        }[k, j]
        s = (P - term).coeff("w", 4 * j)
        assert s == a**2 * x**4 - limit
        rows.append([str(Q(j, k)), s.terms()])
    return {
        "branches": rows,
        "poles": poles(),
        "bounds": budgets,
        "mixed": tests,
        "charts": orders,
    }
