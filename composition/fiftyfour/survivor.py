"""Price the timing of the survivor's identity over the entire price orthant."""

from fractions import Fraction as F

from ..fortyseven.common import get
from .resale import evaluate, events, paths, pieces, value


def gap(H, x, y, w, known):
    # Unique compulsory survivor for the last branch, and 4 outside the pair.
    L = paths(H, x, y)
    G = pieces([(k, max(u, v), j) for k, u, v, j in L])
    B = []
    for z, r, q in [(y, 4, 0), (y, 7 - x, 1), (x, 4, 0)]:
        k, d = H["early"][z][r], H["late"][q][z][r]
        B.append(pieces([(0, d, z), (k, 0, r)]) if known else pieces([(0, d, z)]))
    samples = []
    P = tuple(sorted([x, y]))
    for t in events(G, *B):
        a, b, d = (evaluate(q, t) for q in B)
        g = max(a, b) if known else evaluate(G, t)
        s = max(F(0), F(d - b, w[y] - w[x])) if w[y] > w[x] else F(0)
        bill = s * w[y] + g
        refund = max(F(0), g - max(b, d + s * (w[x] - w[y])))
        assert value(H, P, t, s, w, True, known, True) == bill
        assert value(H, P, t, s, w, False, known, True) == bill - refund
        samples.append((refund, -s, -t, bill))
    v, s, t, bill = max(samples)
    return [x, y, str(v), str(-s), str(-t), str(bill)]


def run(times, inputs):
    H = get("offers", inputs)
    out = []
    for title, w in [("max", H["w"]), ("both", get("resale", inputs)["two_registers"])]:
        for known in (False, True):
            rows = [
                gap(H, x, y, w, known)
                for x in (2, 5)
                for y in range(15)
                if y not in (2, 4, 5)
            ]
            out.append(
                [
                    title,
                    known,
                    sum(F(v[2]) > 0 for v in rows),
                    max(rows, key=lambda v: F(v[2])),
                    rows,
                ]
            )
    return out
