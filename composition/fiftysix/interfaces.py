"""A marked interface on two clocks and on the two-cut transport."""

from time import perf_counter

from ..fiftyfive import lapdomain as lap
from ..fiftyfive import ringhistory as rings
from ..lv_pilot.holonomy import edge_readings, path

I = (1, 0, 0, 1)


def multiply(U, V):
    a, b, c, d = U
    e, f, g, h = V
    return (a * e + b * g, a * f + b * h, c * e + d * g, c * f + d * h)


def extend(U, k):
    a, b, c, d = U
    return (a, a + b, c, c + d) if k == "2" else (b, -a, d, -c)


def product(word):
    u = I
    for letter in word:
        u = extend(u, letter)
    return u


def phase(U):
    a, b, c, d = U
    t = a + d
    if abs(t) > 2:
        return (0, 0)
    if abs(t) == 2:
        return (1 if t == 2 else 2, 1 + int(b == c == 0))
    return ({-1: 3, 0: 4, 1: 6}[t], 2)


def header(k):
    t = "222224" * k
    return t + "2", "2" + t


def geodesic(reps):
    active = {k: tuple(map(product, header(k))) for k in reps}
    found = {}
    seen = {I}
    level = {I: ""}
    while active:
        old_size = len(seen)
        frontier = {}
        for u, w in level.items():
            for n, (x, y) in list(active.items()):
                a, b = phase(multiply(x, u)), phase(multiply(y, u))
                if a != b:
                    found[n] = [len(w), w, *a, *b, old_size]
                    del active[n]
            for j in "24":
                z = extend(u, j)
                if z not in seen:
                    frontier.setdefault(z, w + j)
                    seen.add(z)
        level = frontier
    return [found[n] for n in reps]


def normal(k):
    body = "2s1s1s1s" * (k - 1)
    return "1s" * 4 + body + "2s", "1s" * 5 + body + "1"


def reverse(u):
    return u[::-1].translate(str.maketrans("12", "21"))


def expense(z):
    return 3 * z.count("1") + z.count("2")


def lift(z):
    w = ""
    if z.startswith("s"):
        w = "4"
        z = z[1:]
    while z:
        a, z = z[0], z[1:]
        assert a in "12"
        w += "2" if a == "1" else "242"
        if not z:
            w += "4"
        else:
            assert z[0] == "s"
            z = z[1:]
    return w


def normal_product(z):
    u = I
    for t in z:
        u = multiply(u, product({"1": "24", "2": "2424", "s": "4"}[t]))
    return u


def short_residual():
    catalogue = {}
    for k in (3, 4, 5, 6):
        x, y = normal(k)
        assert [expense(x), expense(y)] == [10 * k + 3, 10 * k + 8]
        for j, u in enumerate((x, y)):
            for a in range(len(u)):
                for b in range(a + 1, min(a + 27, len(u)) + 1):
                    v = u[a:b]
                    if len(v) - v.count("s") > 13:
                        continue
                    for tail in ("", "s", "1", "2"):
                        if not phase(normal_product(v + tail))[0]:
                            continue
                        value = expense(v) - expense(reverse(tail))
                        key = (v, tail)
                        catalogue[key] = value
                        if j == 0 and value >= 18:
                            assert a and b < len(u)
    best = max(catalogue.values())
    assert best == 19
    return {
        "size": len(catalogue),
        "large": sorted([u, v, s] for (u, v), s in catalogue.items() if s > 16),
    }


def test_word(z):
    m = product(z)
    _, positions = path(z.translate(str.maketrans("24", "AB")))
    assert tuple(map(int, edge_readings(positions)[1])) == m
    return m


def family(k):
    x, y = normal(k)
    P, Q = header(k)
    assert Q == P[-1] + P[:-1]
    one, two = test_word(P), test_word(Q)
    for z, T in zip((x, y), (one, two), strict=True):
        assert normal_product(z) in (T, tuple(-v for v in T))
        assert not phase(T)[0]
    assert x[4:19] == "1s1s2s1s1s1s2s1"
    suffix = lift(reverse(x[19:]) + "1" + reverse(x[:4]))
    assert len(suffix) == 10 * k - 14
    r, s = test_word(P + suffix), test_word(Q + suffix)
    assert phase(r)[0] and not phase(s)[0]
    return [k, suffix, phase(r), s[0] + s[3]]


def first_join():
    _, body, maximum, extra = rings.allrows((0,) * 4, False, 2, 4)
    allowed = {v for v in body | set(extra) if v[:2] == (3, 2)}
    assert len(allowed) == 17
    starts = {}
    n = 16
    while len(starts) < len(allowed):
        v = rings.observations(n, 4, False, 2, 4)
        if v in allowed:
            assert rings.observations(n, 4, True, 2, 4) == v
            starts.setdefault(v, n)
        n += 16
    trial = [
        z
        for z in range(16, maximum + 1, 16)
        if rings.observations(z, 4, False, 2, 4) == (3, 2, 1, 1, 0)
    ]
    assert trial == [32] and (3, 2, 1, 1, 0) not in body
    permission = {}
    for v, n in starts.items():
        permission[n] = sum(1 << j for j, y in enumerate([1, 3, 0]) if v[j + 2] == y)
    answer = []
    for mask in range(8):
        possible = [n for n, s in permission.items() if s & mask == mask]
        answer.append([len(possible), min(possible, default=None)])
    assert set(permission.values()) == set(range(7))
    return {
        "starts": [[n, v, permission[n]] for v, n in starts.items()],
        "all": answer,
        "exception_bound": maximum,
    }


def marked():
    U, V = lap.BASE
    p, q = test_word(U), test_word(V)
    assert p == (1, 4, 0, 1) and q == (-3, 2, -2, 1)
    assert multiply(p, q) != multiply(q, p)
    a, b = lap.rings(tuple(map(int, U))), lap.rings(tuple(map(int, V)))
    assert lap.pressure(a) == lap.pressure(b)
    rows = []
    for m in (1, 2, 4, 7, 32):
        row = []
        for t in (0, -1, 1):
            errors = []
            for w in (U, V):
                x, y, z, d = test_word(w * m)
                err = (x * t + z - t) ** 2 + (y * t + d - 1) ** 2
                errors.append(err)
            row.append([t, *errors])
        rows.append([m, row])
    return rows


def run(times, inputs):
    begin = perf_counter()
    experiments = geodesic([1, 2, 3, 4])
    times["suffixes"] = perf_counter() - begin
    return {
        "interfaces": marked(),
        "join": first_join(),
        "residuals": short_residual(),
        "geodesic": experiments,
        "family": [family(k) for k in (3, 4, 6, 9, 16, 24)],
    }
