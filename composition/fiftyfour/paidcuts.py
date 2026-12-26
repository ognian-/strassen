"""Width versus reserve for optimal-to-optimal batches of serial replacements."""

from multiprocessing import Pool

from ..fiftythree._classes import accepts, contact, reachable
from ..fiftythree._cut import layers, preprocess, source, table
from ..fiftythree.compiler import verify
from ..fortyseven.common import get
from ._excess import Near, closed, corridor
from ._serialbatch import exchanges, join, price, shortest
from .common import old


def width(n, costs):
    t = list(range(n))
    F = [t]
    for w in range(2, max(costs.values(), default=1) + 1):
        for (i, j), d in costs.items():
            if d == w:
                t = join(t, i, j)
        if t != F[-1]:
            F.extend([F[-1]] * (w - 1 - len(F)) + [t])
    return F


def at(S, w):
    return S[min(len(S), w) - 1]


def graph(data, S, l, p, base, free):
    bill, G = layers(data, p)
    W = closed(G, base)
    n = len(W)
    contacts = []

    def audit(i, j, X, ops):
        Y, costs = verify(S, p, l, list(X), [ops], bill)
        assert accepts(W[i], X) and accepts(W[j], Y)
        return costs[0]

    for i, A in enumerate(W):
        for j, B in enumerate(W[:i]):
            d, X, Y = contact(A, B)
            h, ops = price(p, X, exchanges(X, Y))
            bills = audit(i, j, X, ops)
            assert max(bills) == h and d == len(ops)
            contacts.append([d, i, j, h, X, ops, bills])
    U = width(n, {(i, j): d for d, i, j, *_ in contacts})
    assert U == base["groups"]
    costs = {}
    family = [[list(range(n))]]
    tests = []
    for h in range(1, max([e for d, i, j, e, *_ in contacts] + [0]) + 1):
        possible = at(free["groups"], h + 1)
        for d, i, j, e, *_ in contacts:
            if e <= h:
                assert possible[i] == possible[j]
                costs[i, j] = d
        M = None
        for d, i, j, e, *_ in sorted(contacts):
            if e <= h or possible[i] != possible[j]:
                continue
            F = width(n, costs)
            limit = next((k for k, T in enumerate(F) if T[i] == T[j]), None)
            if limit is not None and limit < d:
                continue
            if M is None:
                M = Near(corridor(data, p, h))
            record, route = shortest(M, W[i], W[j], limit)
            item = {"edge": [i, j], "reserve": h, "limit": limit, **record}
            if route:
                X, ops = route
                bills = audit(i, j, X, ops)
                assert (
                    max(bills) <= h
                    and d <= len(ops)
                    and (limit is None or len(ops) <= limit)
                )
                costs[i, j] = len(ops)
                item["route"] = [X, ops, bills]
            tests.append(item)
        F = width(n, costs)
        assert all(possible[k] == possible[v] for k, v in enumerate(F[-1]))
        family.append(F)
        if F == U:
            break
    assert family[-1] == U
    return {"prices": family, "contacts": contacts, "tests": tests}


def panel(args):
    j, c, S, P, b, r = args
    data = [preprocess(table(S, l)) for l in range(2)]
    rows = []
    for p, w, k in zip(P[1:], b["cases"], r["cases"], strict=True):
        sides = [
            graph(data[l], S, l, p, k["sides"][l], w["sides"][l]) for l in range(2)
        ]
        choices = []
        for h in range(max(len(z["prices"]) for z in sides)):
            a, both = [
                {"sizes": u["sizes"], "groups": at(z["prices"], h + 1)}
                for u, z in zip(k["sides"], sides)
            ]
            v = reachable(a, both, k["paired"])
            f = w["reachable"]
            assert v[-1] <= f[min(h, len(f) - 1)]
            choices.append(v)
        assert choices[-1] == k["reachable"]
        rows.append({"sides": sides, "reachable": choices})
    return {"program": j, "capacity": c, "cases": rows}


def run(times, inputs):
    with Pool(4) as Q:
        return Q.map(
            panel,
            [
                (*t, b, r)
                for t, b, r in zip(
                    source(), get("serialcuts", inputs), old("openings"), strict=True
                )
            ],
        )
