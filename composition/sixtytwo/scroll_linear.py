"""Reconstruct prospective linear supports on the cubic from all norm-four classes."""

import json
from functools import cache, partial
from itertools import combinations

from ..sixtyone.scroll_chart import A
from ..sixtyone.scroll_descent import SQ, UNITS, r
from ..sixtyone.scroll_field import K, X, galois
from ..sixtyone.scroll_restrict import P
from ..sixtyone.scroll_restrict import reduce_k as red
from ..sixtyone.scroll_surface import HERE
from ._write import emit


@cache
def reduce_tuple(term):
    m = list(term)
    n = 1
    seen = set()
    while len(set(m)) < len(m):
        key = tuple(sorted(m))
        if key in seen:
            return 0, ()
        seen.add(key)
        i = next(i for i in m if m.count(i) > 1)
        if i == 5:
            return 0, ()
        m.remove(i)
        m.remove(i)
        m.extend(((i + 1) % 5, (i + 2) % 5))
        n *= -2
    return n, tuple(sorted(m))


def matrix(v, f=red):
    degree4 = list(combinations(range(6), 4))
    a = [[0] * 6 for _ in degree4]
    for t, _, L in json.loads((HERE / "scroll_chart.json").read_text())["weights"]:
        if t not in UNITS:
            continue
        support = tuple(j for j, k in enumerate(L) if k == 2)
        q = galois(v, t)
        if t % 11 in SQ:
            q *= r[t % 3]
        for j in range(6):
            w, m = reduce_tuple((*support, j))
            if w:
                a[degree4.index(m)][j] += f(q) * w
    return a


def null(a, p=P):
    n = len(a[0])
    t = 0
    piv = []
    for j in range(n):
        pos = next((k for k in range(t, len(a)) if a[k][j] % p), None)
        if pos is None:
            continue
        a[t], a[pos] = a[pos], a[t]
        inv = pow(a[t][j], -1, p)
        a[t] = [u * inv % p for u in a[t]]
        for k, r0 in enumerate(a):
            if k != t:
                a[k] = [(x - r0[j] * y) % p for x, y in zip(r0, a[t], strict=True)]
        piv.append(j)
        t += 1
    out = []
    for k in sorted(set(range(n)) - set(piv)):
        v = [0] * n
        v[k] = 1
        for i, j in enumerate(piv):
            v[j] = -a[i][k] % p
        out.append(v)
    return out


def params():
    psi = K(1)
    for t in A[:5]:
        psi *= 1 - X ** (33 - t)
    for arr, sz, d in json.loads((HERE / "orbit_lattice.json").read_text())["census"][
        "orbit_representatives"
    ]:
        assert sz == 330
        yield sum(x * X ** ((-19 * j) % 33) for j, x in enumerate(arr)) / (33 * psi), d


def reduce_prime(q, z, p):
    return sum(a * pow(z, i, p) for i, a in enumerate(q.n)) * pow(q.d, -1, p) % p


def run():
    data = json.loads((HERE / "scroll_normal.json").read_text())
    M = json.loads((HERE / "scroll_surface.json").read_text())
    l = [K(*x) for x in M["dual"]]
    known = []
    for i, f in enumerate(data["families"]):
        c = M["sections"][i]["coefficients"]
        scale = K(*c["C2"]) * K(*c["theta3"]) / (3 * K(*f["mark"]) ** 2)
        u = K(*f["u"])
        target = [red(x * scale) for x in l] + [1]
        assert null(matrix(u)) == null(matrix(-u)) == [target]
        known.append(target)
    w = K(*data["families"][0]["u"])
    alt = partial(reduce_prime, z=106, p=397)
    assert pow(106, 33, 397) == 1 and pow(106, 3, 397) != 1 and pow(106, 11, 397) != 1
    census = []
    for v, d in params():
        (k,) = null(matrix(v))
        other = null(matrix(v, alt), 397) if 0 in k else []
        if 0 in k:
            assert len(other) == 1 and all(other[0])
        census.append([d, k, other])
    control = [null(matrix(v)) for v in (K(1), K([1, 1]), 2 * w + galois(w, 10))]
    assert not any(control)
    return {"known": known, "control": control, "census": census}


if __name__ == "__main__":
    emit(run)
