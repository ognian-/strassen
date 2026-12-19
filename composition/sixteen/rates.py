"""Direction-record exponents from the full alphabet and its cyclic part."""

from decimal import Decimal as D, localcontext
from .wires import population


def exponent(size, rank, beta):
    if not beta:
        return D(size).ln() / D(2).ln()
    a = D(rank - 1)
    d = D(size - rank)
    if beta * size >= a + 2 * d:
        return D(0)
    # Positive solution for the tilted mean beta, using the stable quadratic formula.
    h = a * (1 - beta)
    if not d:
        t = beta / h
    else:
        root = (h * h + 4 * d * (2 - beta) * beta).sqrt()
        t = 2 * beta / (h + root) if h >= 0 else (root - h) / (2 * d * (2 - beta))
    value = 1 + a * t + d * t * t
    if abs((a * t + 2 * d * t * t) / value - beta) > D("1e-40"):
        raise ArithmeticError("tilt")
    return ((D(size) / value).ln() + beta * t.ln()) / D(2).ln()


def run(times, inputs):
    panel = []
    with localcontext() as ctx:
        ctx.prec = 55
        ticks = [D(i) / 20 for i in range(25)]
        for c, r, k in population():
            table = []
            for beta in ticks:
                full = exponent(c + k, r + k, beta)
                core = exponent(c, r, beta)
                if beta == 1 and c - r > 1 and core <= full:
                    raise ArithmeticError("central rate")
                table.append([format(x, ".12f") for x in (full, core, max(full, core))])
            panel.append(dict(c=c, r=r, l=k, values=table))
    return dict(allowance=[str(t) for t in ticks], panel=panel)
