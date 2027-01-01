"""LXI. Independent Jones readouts, poles and actual replacement charges."""

from itertools import combinations_with_replacement

from .calibrations import old, save


def monomial_steps(f):
    r = []
    for i, w in enumerate(f):
        available = ["a", "d", "e", "l", "r", "u", "y", *f[:i]]
        q = sorted(w)
        ops = [
            L
            for n in (2, 3)
            for L in combinations_with_replacement(available, n)
            if sorted("".join(L)) == q
        ]
        r.append(ops)
    return r


def run():
    graph = old(60, "calibrationsflags")
    rows = []
    for (i, c, v, w), (f, g) in zip(
        graph["charts"], old(55, "coflags")["cubic"]["degree15"], strict=True
    ):
        if i in graph["removed"]:
            continue
        assert min(max(v), max(w)) * 3 > 2 * c and f == g
        ops = monomial_steps(f)
        k = next((j for j, R in enumerate(ops) if not R), 4)
        picks = []
        for j in range(k):
            if len(ops[j][0]) == 2:
                absent = next(
                    z for z in "adelruy" if all(z not in t for t in f[: j + 1])
                )
                assert len(f[j]) > 3
                picks.append([j, absent, ops[j][0]])
        rows.append([i, k, picks, [len(R) for R in ops]])
    powers = []
    for h in (3, 4):
        k = 2 * h + 1
        m = 8 * h
        # Contributions multiplied through by h after subtracting 2m.
        powers.append([h, k, m, 2 * h - k, -h, (k - 2 - m // 4) * h])
    poles = []
    for D in (4, 3, 1):
        for r in range(1, D + 1):
            # Lower bound on twice the u-pole. At degree two the
            # squarefree part specializing to u^2 in both charts is u^2+cde.
            t = 2 * r - (r > 1)
            poles.append([D, r, t, D - r, int(t <= D - r)])
    # Exact exceptional cubic and quartic data with T satisfying n*T+2*d*T^2=k*e.
    # Work in an ordinary polynomial ring before substituting a value of T.
    import sympy as sp

    e, n, d, k, l, g = sp.symbols("e n d k l g")
    S = n + 4 * d * g
    E = (n * g + 2 * d * g * g) / k
    Z = n**2 + 8 * k * d * e
    assert sp.expand((Z - S**2).subs(e, E)) == 0
    probes = {}
    for h in (3, 4):
        F = e ** (4 - h) * l * ((n + S) / 2) ** h
        G = e ** (4 - h) * l * ((n - S) / 2) ** h
        L = (
            e ** (4 - h)
            * l
            * (
                n**3 + 6 * k * d * e * n
                if h == 3
                else n**4 + 8 * k * d * e * n**2 + 8 * k**2 * d**2 * e**2
            )
        )
        J = L - (-2 * k * d) ** h * l**2 * e ** (4 - h)
        A = F / e**4 - 1
        assert sp.expand((F + G - L).subs(e, E)) == 0
        assert sp.expand((F * G - e**4 * (L - J)).subs(e, E)) == 0
        assert sp.cancel(((A + 1) * g**h - l * k**h).subs(e, E)) == 0
        assert (
            sp.cancel(
                ((A**2 - 1) * g**4 - (A - 1) * g ** (4 - h) * l * k**h).subs(e, E)
            )
            == 0
        )
        probes[str(h)] = [str(F), str(L), str(J), str(Z)]
    return {"graph": rows, "powers": powers, "poles": poles, "models": probes}


if __name__ == "__main__":
    save(run())
