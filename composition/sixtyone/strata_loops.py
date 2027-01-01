"""LXI. Finite monodromy of the ten flat residual directions and the actual quartics."""

from collections import Counter
from itertools import product

from .observations import emit


def labels():
    a = []
    for k, l in product((1, 2, 3), repeat=2):
        for j in (0, 1):
            x = k + 4 * j
            y = l + 4 * (1 - j)
            b = (x, y, 8 - 2 * k, k + 4 * (1 - j), l + 4 * j, 8 - 2 * l)
            if all((g * x % 8 < 4) != (g * y % 8 < 4) for g in (1, 3, 5, 7)):
                a.append(b)
    b = [v for v in a if v[2] == v[5] and v[2] != 4]
    c = [v for v in a if v not in b]
    assert all(
        all((v[i] + v[j]) % 8 == 0 for i, j in [(0, 1), (3, 4), (2, 5)]) for v in c
    )
    return b, c


def monodromy():
    # r indexes the roots eta*zeta**r. Continue around 2 and -2.
    a = tuple(j + (-1) ** j for j in range(8))
    b = tuple((j - (-1) ** j) % 8 for j in range(8))
    group = [(tuple(range(8)), 0, 0)]
    for p, u, v in group:
        for g, i, j in [(a, 1, 0), (b, 0, 1)]:
            x = (tuple(g[h] for h in p), (u + i) % 4, (v + j) % 4)
            if x not in group:
                group.append(x)
    return group


def terms(p, k):
    # k-th character turns into a combination of k and k+4.
    c = p[0]
    assert all((p[j] - j - (-1) ** j * c) % 8 == 0 for j in range(8))
    d = k * c % 8
    if d in (0, 4):
        return [(k, d)]
    if d in (2, 6):
        return [((k + 4) % 8, d)]
    return [(k, None), ((k + 4) % 8, None)]


def branch_tests():
    g = monodromy()
    assert len(g) == 32
    w, l = labels()
    plane = {(b[1], b[4], b[2]) for b in l}

    def bitset(p, q):
        fixed = True
        sub = True
        for i, j, k in plane:
            for (r, x), (s, y) in product(terms(p, i), terms(q, j)):
                if (r, s, k) not in plane:
                    sub = False
                if x is None or y is None or (i, j) != (r, s) or (x + y) % 8:
                    fixed = False
        return sub, fixed

    flags = Counter()
    for (p, a, b), (q, c, d) in product(g, repeat=2):
        ps, pf = bitset(p, q)
        modes = [(a + c) % 4, (a + d) % 4, (b + c) % 4, (b + d) % 4]
        ws = modes[0] == modes[3] and modes[1] == modes[2]
        wf = not any(modes)
        for key, z in {
            "plane_set": ps,
            "plane_fixed": pf,
            "quartic_set": ws,
            "quartic_fixed": wf,
            "quartic_two": modes[0] == modes[3] == 0,
            "joint_set": ps and ws,
            "joint_fixed": pf and wf,
        }.items():
            flags[key] += int(z)
    return {
        "group": [[p[0], a, b] for p, a, b in g],
        "stabilizer": dict(flags),
        "index": {k: len(g) ** 2 // v for k, v in flags.items()},
        "quartic": w,
        "plane": l,
    }


def fibres():
    # y=1 on C_s.  q=v/rho, R=(u+/-u^-1)/rho^2.
    out = []
    for p in (41, 73, 97, 113, 137, 193):
        roots = {}
        for i in range(1, p):
            roots.setdefault(i**4 % p, i)
        count = 0
        for x, z in product(range(1, p), repeat=2):
            s = (z**8 - x**8 - 1) * pow(x, -4, p) % p
            if (
                (s * s - 4) % p == 0
                or (2 - s) % p not in roots
                or (-2 - s) % p not in roots
            ):
                continue
            u = x * x % p
            v = z * z * pow(x, -1, p) % p
            du = 2 * x % p
            dz = (8 * x**7 + 4 * s * x**3) * pow(8 * z**7, -1, p) % p
            dv = (2 * z * dz - v) * pow(x, -1, p) % p
            if not dv:
                continue
            raw = []
            for e in (1, -1):
                r = roots[(2 * e - s) % p]
                q = v * pow(r, -1, p) % p
                h = (u + e * pow(u, -1, p)) % p
                t = h * pow(r, -2, p) % p
                assert (t * t - 1 - q**4) % p == 0
                assert r * dv * pow(h, -1, p) % p == r * (x**4 - e) * pow(z, -6, p) % p
                assert (h * du * (1 - e * pow(u, -2, p)) - 2 * v**3 * dv) % p == 0
                raw.append([r, q, t])
            out.append([p, s, x, z, raw])
            count += 1
            if count == 2:
                break
    assert len(out) >= 4
    return out


def run():
    return {"action": branch_tests(), "fibres": fibres()}


if __name__ == "__main__":
    emit(run)
