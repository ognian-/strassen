"""Precision and elapsed time on one advancing primitive point, with one receiver."""

from collections import defaultdict
from functools import cache
from itertools import combinations, product

from ..lvii_pilot import niven_precision as P

# A,B identify the initial point modulo reflection. C=A+B, D=C+operation.
ROWS = (1, 2, 3, 7)
GOALS = {"point": 3, "action": 4, "both": 7}
STARTS = (1, 5, 11, 7)  # low bits are the physical A and B responses
NAMES = (15, 33, 55)


@cache
def physical():
    bank = []
    for j in range(1, 25):
        M = []
        for n in NAMES:
            row = [
                P.read(n, a * j * (5 if u and n == 55 else 1))
                for u in (0, 1)
                for a in STARTS
            ]
            if len(set(row)) == 1:
                continue
            R = next(
                r
                for r in ROWS
                if all(
                    (v != row[0]) == ((i & r).bit_count() % 2)
                    for i, v in enumerate(row)
                )
            )
            levels = P.first(row)
            c = sum(v[0] for v in set(row))
            assert (R, levels, c) in (
                (1, 2, 4),
                (1, 4, 14),
                (2, 3, 10),
                (3, 4, 34),
                (7, 4, 34),
            )
            assert sorted(set(row)) in [
                sorted({P.read(t, a) for a in STARTS}) for t in (15, 33, 35, 55)
            ]
            M.append((R, levels, n))
        bank.append(M)
    return bank


def step(t, e):
    opts = [(0, 0, 0)]
    for R, L, n in physical()[(t - 1) % 24]:
        cost = L if not e else e + (3 if L <= 3 else 4)
        if not any(w == R for w, p, i in opts):
            opts.append((R, cost, n))
    return opts


@cache
def result(state, client, loss):
    return all(
        sum(c for r, c in zip(ROWS, state, strict=True) if (r & d).bit_count() % 2)
        > loss
        for d in range(1, 8)
        if client & d
    )


def update(s, r, loss):
    if not r:
        return s
    k = ROWS.index(r)
    if s[k] > loss:
        return None
    return s[:k] + (s[k] + 1,) + s[k + 1 :]


def optimal(e, loss, length=24):
    empty = (0,) * 4
    cells = [{empty: (0, 0, ())}]
    fronts = {k: [] for k in GOALS}

    @cache
    def cellcost(t, r):
        return next(v for v in step(t, e) if v[0] == r)

    for t in range(1, length + 1):
        J = {}
        for s, (bill, taps, w) in cells[-1].items():
            for r, p, n in step(t, e):
                new = update(s, r, loss)
                if new is not None:
                    val = (bill + p, taps + int(bool(r)), w + (r,))
                    if new not in J or val < J[new]:
                        J[new] = val
        cells.append(J)
        for g, client in GOALS.items():
            vals = [v for s, v in J.items() if result(s, client, loss)]
            if not vals:
                continue
            paid, count, word = min(vals)
            # If it also has minimum slope in e, the minimum extends to every e>=1.
            slopes = min(v[1] for v in vals)
            F = fronts[g]
            if not F or F[-1][1] > paid:
                taps = [[i, *cellcost(i, r)] for i, r in enumerate(word, 1) if r]
                F.append([t, paid, count, slopes, taps])
    return cells, fronts


def deadlines(e, loss, cells, T):
    # At the common hard horizon T, keep every price-optimal state,
    # including routes different from the chosen canonical representative.
    live = {}
    for g, client in GOALS.items():
        end = [s for s in cells[T] if result(s, client, loss)]
        if not end:
            continue
        minimum = min(cells[T][s][0] for s in end)
        ok = [set() for _ in range(T + 1)]
        ok[T] = {s for s in end if cells[T][s][0] == minimum}
        for t in range(T, 0, -1):
            for s, (bill, count, w) in cells[t - 1].items():
                for r, p, n in step(t, e):
                    dest = update(s, r, loss)
                    if dest in ok[t] and cells[t][dest][0] == bill + p:
                        ok[t - 1].add(s)
                        break
        live[g] = ok
    ret = []
    for n in (2, 3):
        for J in combinations(live, n):
            for t in range(T, -1, -1):
                states = set.intersection(*(live[j][t] for j in J))
                if states:
                    _paid, _count, w = min(cells[t][s] for s in states)
                    ret.append([J, t, w])
                    break
    return ret


def inclusion():
    # The 55 tap at one and a reference 15 at three use the same subfield.
    units = STARTS + tuple(24 - a for a in STARTS)
    out = {}
    for z in (0, 1):
        gates = defaultdict(list)
        for a, b in product(units, repeat=2):
            D = P.read(55, a * 5**z)
            C = P.read(15, b * 3)
            bit = int(D != C)
            x = a - b
            predicates = (
                True,
                (x % 8 == 0 or (a + b) % 8 == 0),
                x % 24 == 0 or (a + b) % 24 == 0,
                x % 24 == 0,
            )
            for i, v in enumerate(predicates):
                if v:
                    gates[i].append(bit)
        counts = [[gates[i].count(j) for j in (0, 1)] for i in range(4)]
        assert counts[0] == [32, 32] and [u[z] for u in counts] == [32, 32, 16, 8]
        assert [u[1 - z] for u in counts] == [32, 0, 0, 0]
        out[z] = counts
    return out


def run(times, inputs):
    result = []
    for e, loss in product((0, 1, 2, 7), (0, 1)):
        cells, fronts = optimal(e, loss)
        Ds = [[t, deadlines(e, loss, cells, t)] for t in range(1, 25)]
        changes = [D for i, D in enumerate(Ds) if D[1] and D[1] != Ds[i - 1][1]]
        result.append({"e": e, "lost": loss, "purchases": fronts, "deadlines": changes})
    return {"routes": result, "letters": physical()[:12], "glue": inclusion()}
