"""Exact temporary price for every pair of optimal compiler schedules."""

from multiprocessing import Pool

from ..fiftythree._classes import accepts, reachable
from ..fiftythree._cut import counts, layers, preprocess, source, table
from ._excess import Near, closed, connect, corridor
from .common import old


def graph(data, S, l, p, trial, base):
    bill, G = layers(data, p)
    assert bill == trial["bills"][l] and counts(G) == sum(base["sizes"])
    W = closed(G, base)
    labels = list(range(len(W)))
    (start,) = [i for i, w in enumerate(W) if accepts(w, trial["paths"][l])]
    groups = [labels]
    log = []
    for h in range(1, 5):
        if not any(groups[-1]):
            break
        M = Near(corridor(data, p, h))
        result = connect(M, W, S, l, p, bill, h)
        assert all(
            result["groups"][j] == result["groups"][v] for j, v in enumerate(groups[-1])
        )
        log.append(result)
        groups.append(result["groups"])
    assert not any(groups[-1])
    return {"start": start, "sizes": base["sizes"], "groups": groups, "steps": log}


def job(args):
    j, c, S, P, b, r = args
    data = [preprocess(table(S, l)) for l in range(2)]
    rows = []
    for p, w, k in zip(P[1:], b["cases"][1:], r["cases"], strict=True):
        sides = [graph(data[l], S, l, p, w, k["sides"][l]) for l in range(2)]
        choices = reachable(*sides, k["paired"])
        assert choices[0] == k["reachable"][0] and choices[-1] == k["reachable"][-1]
        a, both = sides
        first = None
        for h in range(len(choices)):
            u, v = [z["groups"][min(h, len(z["groups"]) - 1)] for z in sides]
            if any(
                u[x] == u[a["start"]] and v[y] == v[both["start"]]
                for x, y, _ in k["paired"]
            ):
                first = h
                break
        assert (first == 0) == (w.get("width") == 1) and (first is None) == (
            not w["nested"]
        )
        rows.append({"sides": sides, "reachable": choices, "selected": first})
    return {"program": j, "capacity": c, "cases": rows}


def run(times, inputs):
    with Pool(4) as Q:
        return Q.map(
            job,
            [
                (*t, b, r)
                for t, b, r in zip(
                    source(), old("compiler"), old("openings"), strict=True
                )
            ],
        )
