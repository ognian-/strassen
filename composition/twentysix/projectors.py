"""Specialize the turnback equations over Z/(p^3)[s]/s^2."""

from collections import defaultdict
from ..planar_pilot import trees, dyck, matching, loops


def solve(n, p):
    mod = p**3
    states = [matching(dyck(t)) for t in trees(n)]
    one = states.index(tuple(reversed(range(2 * n))))
    system = defaultdict(list)
    for i in range(2 * n - 1):
        if i == n - 1:
            continue
        for j, t in enumerate(states):
            m = list(t)
            a, b = m[i : i + 2]
            loop = a == i + 1
            if not loop:
                m[i], m[i + 1] = i + 1, i
                m[a], m[b] = b, a
            system[i, tuple(m)].append((j, int(loop)))
    # Eliminate on the constant matrix and lift the differentiated RHS.
    rows = sorted(system.values(), key=len)

    def linear(rhs):
        piv = {one: ({}, rhs[0])}
        order = {one: 0}
        for row, d in zip(rows, rhs[1:]):
            w = dict.fromkeys((j for j, _ in row), 1)
            while w:
                h = min(w, key=lambda j: order.get(j, len(states)))
                if h not in piv:
                    j = next((k for k, u in w.items() if u % p), None)
                    if j is None:
                        break
                    inv = pow(w.pop(j), -1, mod)
                    order[j] = len(piv)
                    piv[j] = ({k: (a * inv) % mod for k, a in w.items()}, d * inv % mod)
                    break
                a = w.pop(h)
                v, b = piv[h]
                d = (d - a * b) % mod
                for j, u in v.items():
                    c = (w.get(j, 0) - a * u) % mod
                    if c:
                        w[j] = c
                    else:
                        w.pop(j, None)
            if len(piv) == len(states):
                break
        assert len(piv) == len(states)
        x = [0] * len(states)
        for j, (r, b) in reversed(piv.items()):
            x[j] = (b - sum(x[k] * a for k, a in r.items())) % mod
        assert x[one] == rhs[0] and all(
            (sum(x[j] for j, _ in r) - d) % mod == 0 for r, d in zip(rows, rhs[1:])
        )
        return x

    v = linear([1] + [0] * len(rows))
    deriv = linear([0] + [-sum(v[j] * z for j, z in r) for r in rows])
    trace = (
        sum(b + a * loops(t, states[one]) for t, a, b in zip(states, v, deriv)) % mod
    )
    assert sum(v) % mod == 0 and trace == (-1) ** (p + 1) * 2 * p % mod
    return dict(
        p=p,
        n=n,
        identity=one,
        equations=len(rows) + 1,
        value=v,
        derivative=deriv,
        trace=trace,
    )
