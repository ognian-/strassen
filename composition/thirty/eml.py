"""Liveness lower bound at the last update of the retained intersection graph."""

from ..twentynine.ownership import Held, e
from .common import old


def run(times, inputs):
    X, *_ = e.prior.prior.prior.old.prior.walsh_data()
    proofs = []
    for edits, n, (win, before, i, j, a, b, c) in old("ownership")["eml"]:
        assert n == 1
        g = Held(X, edits, True)
        g.begin(a)
        g.update(a, i)
        g.exchange(a, b, "shared")
        g.update(b, j - i)
        g.exchange(b, c, "shared")
        J = g.prior[1]
        g.update(c, len(edits) - j - 1)
        outputs = set(g.out) - {None}
        start = len(g.source)
        g.update(c, 1)
        end = len(g.source)
        retained = set(g.inputs) | {J, g.one}
        assert len(retained) == 18
        d = g.source[start][-1]
        h = g.source[start + 1][3]
        gates = {i + g.initial: row for i, row in enumerate(g.code)}
        assert gates[h][0] == g.one
        r = gates[h][1]
        paths = []
        late = []
        for y, x, sign, H, t in g.source[start + 1 : end]:
            assert H == h and d == x
            u = gates[t][1]
            z = gates[u][0]
            m = gates[z][1]
            assert gates[m] == (y, g.one)
            assert (gates[z][0], gates[t][0]) == ((d, h) if sign < 0 else (h, d))
            if sign > 0:
                late.append(t)
            paths.append([y, m, z, u, t])
        assert {p[0] for p in paths} == outputs and len(outputs) == 15
        g0, z0 = d + 1, d + 2
        assert gates[g0] == (d, g.one) and gates[z0] == (d, g0)
        assert gates[r][1] == g.one and gates[gates[r][0]] == (g.one, z0)
        bank = retained | {d, g0, z0}
        assert len(bank) == 21 and len(bank.union(*paths)) == 21 + 75
        assert set(g.out) - {None} == {p[-1] for p in paths}
        # J and all inputs must persist to close or exit.
        assert g.prior[1] == J
        g.close(c)
        assert any(q[0] == J for q in g.source[end:])
        assert J not in g.inputs
        proof = g.finish(True)
        assert [proof[k] for k in ("source", "gates", "peak")] == win
        assert win[-1] == len(bank) + len(paths) + 1 == 37
        proofs.append(
            dict(
                edits=edits,
                cut=z0,
                bank=sorted(bank),
                paths=paths,
                late=late,
                owner=g.owners[-1],
                held=J,
                upper=win,
                fresh=before,
            )
        )
    return proofs
