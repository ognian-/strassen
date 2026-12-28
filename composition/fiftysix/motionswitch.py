"""One offered bank revision after disclosure and before a reported copy loss."""

from collections import Counter
from fractions import Fraction as Q
from functools import cache

from ..fiftyfive._motionbill import price
from ..fiftyfive._motionmenus import demands
from ..fiftyfour._walkmenus import blockers, mask, pack
from ..fortyseven.common import past
from ..liv_pilot.punctures import cells, conjugacy, ray_reader, reduce_word, spatial


def market(free, R, W, I):
    old = past(55, "motionsummary")["free" if free else "based"]
    panels = old["menus"]
    labels = old["tariff"]["peak_total_orders"]
    orders = labels[0][2]
    assert all(set(U) == set(V) for U, V in zip(panels, orders, strict=True))
    C = demands(R, W, False, free)
    table = []

    @cache
    def charge(i, S):
        k = S.bit_count()
        restricted = (x for x in W[i] if S >> (abs(x) - 1) & 1)
        w = conjugacy(restricted) if free else reduce_word(restricted)
        return w, 16 + 7 * k + price(k, len(w))

    for _, _, L, q, h in C:
        j = next(j for j, U in enumerate(panels) if all(mask(U) & x for x in q))
        U = mask(panels[j])

        def bill(A, L=L):
            d = {}
            fees = []
            for i in L:
                w, p = charge(i, A)
                v = R[i]["free"] if free else i
                assert d.setdefault(w, v) == v
                fees.append(p)
            return [max(fees), sum(fees), A]

        options = [
            bill(z) for z in blockers(tuple(x & I for x in q)) if z.bit_count() <= 12
        ]
        panel = [v for v in options if not v[2] & ~U]
        variants = []
        for _, _, order in labels:
            S = 0
            for t in order[j]:
                if all(S & z for z in q):
                    break
                S |= 1 << (t - 1)
            variants.append(bill(S))
        table.append((len(L), variants, panel, options))
    return table, labels


def envelope(rows, kind, rate, details=False):
    # The chosen subset and alternative bank are fixed by the public
    # table and policy, computed before looking at any reading.
    edges = []
    for i, (z, E, O, G) in enumerate(rows):
        E = E[:1]
        if kind == "early":
            routes = [(E, 0, False)]
        elif kind == "subset":
            routes = [(O, 0, False)]
        elif kind == "late":
            routes = [(G, rate, True)]
        elif kind == "change":
            routes = [(E, 0, False), (O, rate, False)]
        else:
            assert kind == "both"
            routes = [(E, 0, False), (G, rate, True)]
        for R, P, install in routes:
            for a, b, u in R:
                d = (2 if kind != "late" else 0) + (P if u else 0)
                edges.append((a + d, b + d * z, i, u, install))
    choices = {}
    answer = []
    total = 0
    events = Counter()
    for a, b, i, u, install in sorted(edges):
        cur = choices.get(i)
        if cur and b >= cur[0]:
            continue
        total += b - (cur[0] if cur else 0)
        choices[i] = b, u, install
        if len(choices) == len(rows):
            if answer and answer[-1][0] == a:
                answer.pop()
            answer.append([a, total])
    if details:
        for i, (b, u, install) in choices.items():
            events[bool(install and u), u.bit_count()] += rows[i][0]
    return answer, [[*x, z] for x, z in sorted(events.items())]


def crossings(T, labels):
    m = sum(z for z, E, O, G in T)
    late = sum(min(q[1] for q in G) for z, E, O, G in T)
    volume = sum(z for z, E, O, G in T if G[0][2])
    lines = []
    for j, (peak, total, _) in enumerate(labels):
        assert total == sum(E[j][1] + 2 * z for z, E, O, G in T)
        assert peak == max(E[j][0] + 2 for z, E, O, G in T)
        fixed = labels[-1][1]
        thresholds = Counter()
        for z, E, O, G in T:
            delta = E[j][1] - min(q[1] for q in G)
            assert delta >= 0
            if delta:
                thresholds[Q(delta, z)] += z
        u = 0
        y = late + 2 * m
        slope = sum(thresholds.values())
        lo = hi = None
        values = []
        for w, count in sorted(thresholds.items()):
            v = y + slope * (w - u)
            if lo is None and v < late + volume * w:
                lo = u + Q(y - late - volume * u, volume - slope)
            if hi is None and v >= fixed:
                hi = u + Q(fixed - y, slope)
            values.append([str(w), str(v), count])
            u, y = w, v
            slope -= count
        assert y == total and lo is not None and hi is not None
        lines.append([peak, total, str(lo), str(hi), values])
    return [late, volume, lines]


def run(times, inputs):
    R, I, _, _ = pack(3)
    read = ray_reader(3, [p for p, *_ in cells(3)])
    W = [read(spatial(r["word"])) for r in R]
    out = {}
    for free in (False, True):
        T, labels = market(free, R, W, mask(I))
        rows = []
        for kind in ("early", "subset", "change", "both", "late"):
            for p in (
                [0]
                if kind in ("early", "subset")
                else [0, 2, 4, 8, 16, 24, 32, 48, 64, 96, 128]
            ):
                rows.append(
                    [kind, p, *envelope(T, kind, p, kind == "both" and p == 16)]
                )
        out["free" if free else "based"] = [rows, crossings(T, labels)]
    return out
