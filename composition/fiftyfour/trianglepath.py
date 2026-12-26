"""Follow the entire real n interval for three origins, including all ties."""

from fractions import Fraction as Q

from ..fiftythree._bounds import band
from ._parametric import EVENTS, Dual, active, along, switch
from ._triangles import segments, tile


def compare(m, row):
    (a, b), proof = switch(m, *row)
    n = band(a, b)
    w = band(*(Q(x, 10**30) for x in proof["w"]))
    u, v, key, _ = row
    A, B = [active(m, Dual(n, 1), Dual(w, 0, 1), k) for k in (u, v)]
    delta = -B["root"].n / B["root"].w + A["root"].n / A["root"].w
    step = B["T"][0].a - A["T"][0].a
    if key == "endpoint":
        # At coalescence h_v=0. The envelope and endpoint curves have
        # equal slopes. Normalize the contact curvature by (1+X).
        assert delta.l <= 0 <= delta.h
        t, c = (j.a for j in B["T"][1:])
        q = m + w
        X = ((2 * q + 1) / (2 * (2 + q + n))).sqrt()
        angle2 = (2 * q + 3) / (4 * (2 * n + 1) * (q + n + 2) ** 2)
        curvature = (1 + t * c) * angle2 / (1 + X)
        term = -curvature * along(A, "endpoint") ** 2 / B["root"].w
        assert term.l > 0
        proof["second_jump"] = term.report(22)
    elif key == "delta":
        assert delta.l > 0 and step.h < 0
    else:
        assert key == "opposite" and delta.h < 0
    proof["first_jump"] = delta.report(22)
    proof["vertex_change"] = step.report(22)
    return proof


def run(times, inputs):
    result = []
    for m, events in EVENTS.items():
        changes = [compare(m, h) for h in events]
        tiles = [tile(m, *row) for row in segments(m)]
        assert all(min(t["gaps"].values()) > 0 for t in tiles)
        result.append({"m": m, "crossings": changes, "cover": tiles})
    return result
