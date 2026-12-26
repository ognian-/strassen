"""Which active contacts can be removed in the local directional test?"""

from collections import Counter
from fractions import Fraction as Q

from ..fiftythree._bounds import I, band
from ..fortyseven.common import get
from ._contact import legs, marks, old_gradient
from ._parametric import Dual, active, alpha, test
from .common import old


def det(u, v, w):
    return sum(u[i] * (v[i - 2] * w[i - 1] - v[i - 1] * w[i - 2]) for i in range(3))


def respond(m, n, w, k):
    V = active(m, Dual(n, 1), Dual(w, 0, 1), k)
    x, t, c = [q.a for q in V["T"]]
    z, p, r, s, h, j, _l = V["U"]
    sides = [(p, 0, 2, -1), (r, 0, 1, 1), (s, 1, 2, 1)]
    if k in "IE":
        sides.append((z, 0, 2, -1))
    else:
        sides.append((j if k == "J" else h, 0, 1, 1))
    G = []
    drift = []
    for point, l, o, a in sides:
        v = [x, t, c]
        row = [I.from_number(0)] * 3
        row[l] = a * (v[o] - alpha(point).a)
        row[o] = a * (v[l] - alpha(point).a)
        G.append(row)
        f = a * test(Dual(v[l]), Dual(v[o]), point)
        assert f.a.l <= 0 <= f.a.h
        drift.append(f)
    cof = [(-1) ** i * det(*(G[:i] + G[i + 1 :])) for i in range(4)]
    p = [g / sum(cof) for g in cof]
    assert all(v.l > 0 for v in p)

    def rate(k):
        return sum(a * getattr(b, k) for a, b in zip(p, drift, strict=True))

    slope = -rate("w")
    assert slope.l > 0
    predicted = rate("n") / slope
    actual = -V["root"].n / V["root"].w
    diff = predicted - actual
    assert diff.l <= 0 <= diff.h and diff.absmax() < 10**55
    return {
        "m": m,
        "n": n.report(40),
        "kind": k,
        "active": "PRS" + ("Z" if k in "IE" else k),
        "balance": [a.report() for a in p],
        "release": [(a / slope).report() for a in p],
        "slope": predicted.report(),
    }


def run(times, inputs):
    supports = get("takeover", inputs)["P"]["rows"]
    triangle = get("trianglepath", inputs)
    samples = get("widthguards", inputs)
    moving = []
    for r in samples:
        moving.append(
            respond(
                r["m"],
                I.from_number(r["n"]),
                band(*(Q(v, 10**30) for v in r["w"])),
                r["kind"],
            )
        )
    changes = []
    for panel in triangle:
        for h in panel["crossings"]:
            n = band(*(Q(t, 10**40) for t in h["n"]))
            w = band(*(Q(t, 10**30) for t in h["w"]))
            a, b = [respond(panel["m"], n, w, j) for j in h["transition"]]
            jump = [
                y - x for x, y in zip(reversed(a["slope"]), b["slope"], strict=True)
            ]
            if h["event"] == "endpoint":
                assert jump[0] <= 0 <= jump[1]
            elif h["event"] == "delta":
                assert jump[0] > 0
            else:
                assert jump[1] < 0
            changes.append([a, b, jump])
    fox = []
    for item in old("foxfaces")["active"]:
        fox.append([item["level"], item["tied"], marks(old_gradient(item))])
    edges = [legs(r, h["events"]) for r, h in enumerate(supports)]
    counts = Counter()
    for group in edges:
        for v, names, _u, ends in group:
            assert not ends[1][0] or ends[1][0][0] < 3
            for where, _val in ends:
                for k in where:
                    counts[str(names[k])] += 1
    return {
        "moving": moving,
        "crossings": changes,
        "old": fox,
        "edges": edges,
        "disappear": dict(counts),
    }
