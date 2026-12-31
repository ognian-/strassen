"""Loss before stream disclosure and positive heat with an unknown corner."""

from itertools import combinations, product
from math import pi, sin


def trank(rows):
    # A row is a vector of integer coefficients, reduced only on use.
    A = {}
    for r in rows:
        v = [x % 3 for x in r]
        while any(v):
            k = next(i for i, x in enumerate(v) if x)
            if k not in A:
                A[k] = [x * v[k] % 3 for x in v]
                break
            v = [(a - v[k] * b) % 3 for a, b in zip(v, A[k], strict=True)]
    return len(A)


def bank(m, a, b):
    # Each retained report row as a signed sum of the initial 2a unknowns
    # and precisely the later requested trits.
    h = b - a
    n = m + a
    units = [tuple(int(i == j) for j in range(n)) for i in range(n)]

    def total(V):
        return tuple(map(sum, zip(*V, strict=True)))

    def diff(x, y):
        return tuple(a - b for a, b in zip(x, y, strict=True))

    cards = [m, m + 1]
    row = {}
    groups = []
    for i in range(a):
        u, v = units[2 * i : 2 * i + 2]
        trit = (u, v, total([u, v]))
        places = [i % 2, i % 2, 1 - (i % 2)]
        groups.append([])
        for x, t in zip(trit, places, strict=True):
            groups[-1].append(len(row))
            row[len(row)] = t, x
    last = 1
    row[len(row)] = (
        last,
        total([diff(units[2 * i], units[2 * i + 1]) for i in range(a)]),
    )
    free = [cards[i] - sum(k == i for k, v in row.values()) for i in (0, 1)]
    assert min(free) >= 0
    assert min(free) >= 2 if h <= 2 else (min(free) >= h // 2 and sum(free) >= h + 1)
    losing = 0
    for i, j in combinations(row, 2):
        assert trank([v for k, (side, v) in row.items() if k not in (i, j)]) == 2 * a
        losing += 1
    trials = 0
    margins = [m, m]
    for death, w in product(range(2 * m + 1), range(2)):
        old = row.copy()
        if death < len(row):
            lost = death
        else:
            lost = None
        bad = old[lost][0] if lost is not None else int(death - len(row) >= free[0])
        if lost is not None:
            del old[lost]
        anchor = death // 3 if death < 3 * a else 0
        # The old joint checksum has served its purpose. If a previously
        # blank address dies, reuse the old checksum slot for a fresh report.
        old.pop(3 * a, None)
        blank = [
            cards[i] - sum(t == i for t, v in old.values()) - int(bad == i)
            for i in (0, 1)
        ]
        if h <= 2:
            fresh = [1 - bad, 1 - bad] + [bad] * (h - 1)
        else:
            u = min(h - 1, blank[0])
            fresh = [0] * u + [1] * (h + 1 - u)
        assert all(
            fresh.count(i) <= blank[i] and fresh.count(i) <= h + 1 for i in (0, 1)
        )
        assert h == 1 or (fresh.count(bad) <= h - 1 and fresh.count(1 - bad) <= h)
        selected = [units[2 * g + w] for g in range(a)]
        visible = list(old.values())
        for j in range(1, h + 1):
            v = units[2 * a : 2 * a + j]
            visible = (
                list(old.values())
                + list(zip(fresh[1 : j + 1], v, strict=True))
                + [(fresh[0], total([selected[anchor], *v]))]
            )
            need = selected + v
            for i in range(len(visible)):
                rows = [x for k, (t, x) in enumerate(visible) if i != k]
                assert trank(rows) == trank([*rows, *need])
                trials += 1
        for trusted in (0, 1):
            retained = []
            for g, G in enumerate(groups):
                if g == anchor and h == 1 and trusted != bad:
                    continue
                # One surviving trusted old slot per group suffices.
                if G[w] in old and old[G[w]][0] == trusted:
                    retained.append(old[G[w]])
                else:
                    retained.extend(old[t] for t in G if t in old)
            retained += visible[len(old) :]
            used = sum(t == trusted for t, x in retained) + (trusted == bad)
            margin = cards[trusted] - used - (m - b)
            assert margin >= 0
            margins[trusted] = min(margins[trusted], margin)
            for i, (tag, _) in enumerate(retained):
                if tag == trusted:
                    continue
                rows = [x for k, (t, x) in enumerate(retained) if k != i]
                assert trank(rows) == trank([*rows, *need])
                trials += 1
    return {
        "m": m,
        "a": a,
        "b": b,
        "price": m + 2 * a + b + 1,
        "free": free,
        "margin": margins,
        "initial": losing,
        "trials": trials,
    }


def crossover():
    from math import exp

    from scipy.integrate import quad

    out = []
    for d, l in product((2, 3), (1, 2, 5)):
        for eta in (1 / 8, 1 / 32):
            rows = []
            for tau in (1 / 64, 1 / 16, 1 / 4, 1, 4):
                z = 8 * sin(pi * l / 5) ** 2 * tau
                if l == 5:
                    rows.append([tau, 0, 0, 0, 0])
                    continue

                def marked(w, z=z, d=d, eta=eta):
                    u = w ** (2 * d)
                    return exp(-z * u / (1 + u * eta ** (2 * d)))

                def limit(w, z=z, d=d):
                    return exp(-z * w ** (2 * d))

                rows.append(
                    [
                        tau,
                        *[quad(marked, a, 2 / eta + a)[0] for a in (0, 1)],
                        *[quad(limit, a, float("inf"))[0] for a in (0, 1)],
                    ]
                )
            out.append([d, l, eta, rows])
    return out


def run():
    return {
        "bank": [
            bank(*z) for z in [(4, 1, 2), (5, 2, 3), (5, 2, 4), (7, 3, 6), (8, 3, 7)]
        ],
        "heat": crossover(),
    }
