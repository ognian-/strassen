"""Sell the single disclosure on any date of the common recombination prefix."""

from fractions import Fraction
from heapq import heappop, heappush
from itertools import pairwise
from time import perf_counter

from ..fiftyfive.blindwrites import Fixed, Label
from ..fiftyfour._writecost import charges, costs, junction, legs, placement
from ..fiftyfour.common import past


def labels(row, index):
    c = tuple(map(int, row["corners"]))
    t = row["dual"]
    x, j, _ = t["edge"]
    h = (x, int(junction(len(c))[1][x, j]))[index]
    out = []
    for (s, U, V), weights in zip(legs(c), t["groups"], strict=True):
        out.append(Label(charges(len(c), U, V)[0][h], costs(c)[s][0][h], weights))
    return out, placement(c).tolist(), h


def joint(L):
    """Minimum common word, breaking ties by shortest length."""
    src = L.start
    dist = {src: (0, 0, ())}
    todo = [(*dist[src], src)]
    answers = {}
    while todo:
        d, a, p, x = heappop(todo)
        if (d, a, p) != dist[x]:
            continue
        if (k := L.goal(x)) is not None:
            answers.setdefault(k, (d, a, p))
        for j, (y, t) in enumerate(L.edges(x)):
            q = d + t, a + 1, p + (j,)
            if y not in dist or q < dist[y]:
                dist[y] = q
                heappush(todo, (*q, y))
    return answers, len(dist)


def blind(lists, goals):
    F = [joint(L) for L in lists]
    alternatives = []
    for i, Q in enumerate(goals):
        if all(x in g for x, (g, _) in zip(Q, F, strict=True)):
            terms = [g[x] for x, (g, _) in zip(Q, F, strict=True)]
            alternatives.append(
                (
                    sum(c for c, n, p in terms),
                    sum(n for c, n, p in terms),
                    i,
                    [p for c, n, p in terms],
                )
            )
    return min(alternatives, default=None), [v for g, v in F]


def exact(L, limit, targets):
    """Keep the cheapest prefix reaching each actual tuple at the given date."""
    F = {L.start: (0, ())}
    result = {k: [] for k in targets}
    for _ in range(limit + 1):
        for k in targets:
            result[k].append(min((d + L.remainder(x, k), p) for x, (d, p) in F.items()))
        G = {}
        for x, (d, p) in F.items():
            for j, (y, t) in enumerate(L.edges(x)):
                value = (d + t, p + (j,))
                if y not in G or value < G[y]:
                    G[y] = value
        if not G:
            break
        F = G
    return result


def total(lists, goals, limit):
    J = [exact(L, limit, {q[i] for q in goals}) for i, L in enumerate(lists)]
    best = {}
    for i, Q in enumerate(goals):
        data = {0: (0, ())}
        for k, F in zip(Q, J, strict=True):
            new = {}
            for n, (a, p) in data.items():
                for m, (b, w) in enumerate(F[k][: limit + 1 - n]):
                    z = a + b, p + (w,)
                    if n + m not in new or z < new[n + m]:
                        new[n + m] = z
            data = new
        for n, (a, p) in data.items():
            candidate = (a, i, p)
            if n not in best or candidate < best[n]:
                best[n] = candidate
    assert len(best) == limit + 1
    return [best[i] for i in range(limit + 1)]


def graph(L):
    todo = [L.start]
    seen = {L.start}
    best = float("inf")
    for x in todo:
        for y, w in L.edges(x):
            best = min(best, w)
            if y not in seen:
                seen.add(y)
                todo.append(y)
    return best


def pivot(L, x, mu):
    for i, (y, w) in enumerate(L.edges(x)):
        if w == mu and (x, w) in L.edges(y):
            return i, L.edges(y).index((x, w))
    return None


def residual(L, targets, mu):
    src = L.start
    dist = {(src, 0): (0, 0, ())}
    todo = [(0, 0, (), src)]
    while todo:
        c, d, p, x = heappop(todo)
        if dist[x, d % 2] != (c, d, p):
            continue
        for j, (y, w) in enumerate(L.edges(x)):
            q = c + w - mu, d + 1, (*p, j)
            state = (y, (d + 1) % 2)
            if state not in dist or q < dist[state]:
                dist[state] = q
                heappush(todo, (*q, y))
    F = {}
    for k in targets:
        G = {}
        for (x, r), (c, d, p) in dist.items():
            value = c + L.remainder(x, k), d, p
            if r not in G or value < G[r]:
                G[r] = value
        F[k] = G
    return F


def period(lists, goals):
    mu = min(map(graph, lists))
    data = [residual(L, {q[i] for q in goals}, mu) for i, L in enumerate(lists)]
    best = {}
    for i, Q in enumerate(goals):
        table = {0: (0, 0, ())}
        for k, F in zip(Q, data, strict=True):
            new = {}
            for r, (a, m, p) in table.items():
                for s, (b, n, w) in F[k].items():
                    cand = a + b, m + n, p + (w,)
                    if r ^ s not in new or cand < new[r ^ s]:
                        new[r ^ s] = cand
            table = new
        for r, (a, d, p) in table.items():
            if r not in best or (a, d, i, p) < best[r]:
                best[r] = a, d, i, p
    out = []
    for r in range(2):
        a, d, i, p = best[r]
        pumps = []
        for l, (L, w) in enumerate(zip(lists, p, strict=True)):
            x = L.start
            for j in range(len(w) + 1):
                if z := pivot(L, x, mu):
                    pumps.append((l, j, *z))
                if j < len(w):
                    x = L.edges(x)[w[j]][0]
        out.append((a, d, i, p, min(pumps, default=None)))
    return mu, out


def intervals(values):
    rows = []
    for i, d in enumerate(values):
        low = max(
            (Fraction(d - v, i - j) for j, v in enumerate(values[:i])),
            default=Fraction(0),
        )
        high = min(
            (Fraction(v - d, j - i) for j, v in enumerate(values) if j > i),
            default=None,
        )
        if high is None or high >= low:
            rows.append([i, str(low), str(high) if high is not None else None])
    return rows


def frame(row, index, control):
    A, goals, h = labels(row, index)
    assert h == control["frames"][index]
    result = []
    B, states = blind(A, goals)
    H = max(control["paths"][index]["free"] + 1, B[1])
    for key in ("paths", "fixed"):
        if key == "fixed":
            A = [Fixed(L) for L in A]
            B, states = blind(A, goals)
        old = control[key][index]
        assert (B and B[0]) == (old["blind"] and old["blind"][0])
        F = total(A, goals, H)
        V = [v for v, i, p in F]
        assert all(a <= b for a, b in pairwise(V))
        z = old["free"]
        assert H > z and V[0] == V[z] == old["last"][0] and V[z + 1] == old["first"][0]
        if B and B[1] <= H:
            assert V[B[1]] <= B[0]
        mu, repeats = period(A, goals)
        assert all(w[-1] is not None and w[1] <= H for w in repeats)
        for d, cost in enumerate(V):
            offset, first, *_ = repeats[d % 2]
            assert cost >= offset + d * mu
            assert (cost == offset + d * mu) == (d >= first)

        tariff = intervals(V)
        result.append(
            {
                "states": states,
                "permanent": B,
                "slope": mu,
                "rays": repeats,
                "dated": F,
                "tariff": tariff,
                "dates": [intervals(V[: n + 1]) for n in range(H)],
                "mean": str(Fraction(B[0], B[1])) if B else None,
                "mean_premium": str(Fraction(V[-1] - V[z], H - z)),
            }
        )
    return {"frame": h, "horizon": H, "sorted": result[0], "fixed": result[1]}


def run(times, inputs):
    begin = perf_counter()
    out = []
    old = past(55, "blindwrites")
    for row, V in zip(
        (r for r in past(54, "splitduals")["cases"] if r["dual"]), old, strict=True
    ):
        c = row["corners"]
        assert c == V["corners"]
        cases = [frame(row, i, V) for i in range(2)]
        out.append({"corners": c, "prices": cases})
        times[c] = perf_counter() - begin
        begin = perf_counter()
    return out
