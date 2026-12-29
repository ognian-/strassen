"""Column extension on the exceptional circles for one marked side."""

from itertools import combinations

from ..fortyseven.common import get
from ._magnitudes import scalar_test
from ._singlecell import Exceptions, c, disjoint, sign

REQUIRES = ("fourcells",)


def prepare(A, s, t, d, nz):
    H = (s, -t, t, -s) * 4
    K = (-t, -s, s, t) * 4
    if not nz(d) or not nz(s - t) or not nz(s + t):
        return None
    data = []
    for a, b in A:
        ka = d - H[a]
        kb = d - H[b]
        v = ka - kb
        if not (nz(ka) and nz(kb) and nz(v)):
            return None
        g = [ka * sign(b, Y) - kb * sign(a, Y) for Y in range(16)]
        f = [ka * sign(a, Y) + kb * sign(b, Y) for Y in range(16)]
        u = ka * K[a] + kb * K[b]
        data.append((v, g, f, u, (-kb, ka)))
    if not disjoint(A, [a[-1] for a in data], nz):
        return None
    i = next((i for i, w in enumerate(data) if nz(w[3])), 0)
    v, g, f, u, _ = data[i]
    V = [
        [v * b - r * a for b, a in zip(h, g, strict=True)]
        for j, (r, h, _, _, _) in enumerate(data)
        if j != i
    ]
    F = [
        [u * b - r * a for b, a in zip(h, f, strict=True)]
        for j, (_, _, h, r, _) in enumerate(data)
        if j != i
    ]
    return V, F, g


def circle(s, t, d, nz):
    return nz(s) and nz(t) and nz(s - d) and nz(t - d) and nz(s + d) and nz(t + d)


def search(A, params, test, gate=None, accept=circle):
    def at(P, nz):
        if not accept(*P, nz):
            return []
        data = prepare(A, *P, nz)
        if not data:
            return []
        if gate and not scalar_test(gate, *data, nz):
            return []
        return test(data, nz)

    points = Exceptions()
    generic = at(params, points)
    specials = []
    for x in sorted(points.special):
        values = tuple(
            sum(int(a) * x**j for (j,), a in p.items()) if hasattr(p, "items") else p
            for p in params
        )
        num = at(values, bool)
        if num:
            specials.append((x, num))
    return generic, specials


def budget(other):
    # The third and fourth remaining scalar components cost at most six total.
    p = [Y for Y in other if len(Y) == 2]
    q = [Y for Y in other if len(Y) == 3]
    return p + [(Y, Z) for Y, Z in combinations(q, 2) if set(Y).isdisjoint(Z)]


def run(times, inputs):
    result = []
    records = get("fourcells", inputs)["extensions"][0]["surviving"]
    for A, Y, [curve], points in records:
        assert not points
        d = 1 + c * c
        s, t = {
            "x**2 - 2*x + y**2": (2, 2 * c),
            "x**2 + y**2 - 2*y": (2 * c, 2),
            "x**2 + y**2 + 2*y": (2 * c, -2),
        }[curve]
        pool = tuple(
            Z
            for r in (2, 3)
            for Z in combinations(sorted(set(range(3, 16)) - set(Y)), r)
        )

        def test(data, nz, pool=pool):
            return budget([Z for Z in pool if scalar_test(Z, *data, nz)])

        result.append(
            {
                "pairs": A,
                "gate": Y,
                "curve": curve,
                "remaining": search(A, (s, t, d), test, Y),
            }
        )
    return result
