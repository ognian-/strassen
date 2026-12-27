"""Finite cube obstructions for seeded direct lookup with a four-write peak."""

from functools import reduce
from itertools import combinations
from operator import xor

from pysat.card import CardEnc
from pysat.formula import WCNF
from pysat.solvers import Solver


def swap(word):
    return "".join(sorted(word.translate(str.maketrans("acil", "cali"))))


def rigid(levels, zero, centre, weights):
    """Ordinary subsets are forced up to deleting one complete pair."""
    weights = {**weights, zero: 0}
    fixed = {}
    ordinary = set(levels[1])
    for d, group in enumerate(levels):
        for x in group:
            if not set(x) <= ordinary:
                continue
            word = x
            if centre and set(centre) <= set(x):
                word = "".join(j for j in word if j not in centre)
            code = reduce(xor, (weights[j] for j in word), 0)
            fixed[x] = {code: d - int(bool(zero and zero in x))}
    return fixed


def single(levels, zero, centre):
    active = [a for a in levels[1] if a != zero]
    return rigid(levels, zero, centre, {a: 1 << i for i, a in enumerate(active)})


def shared(levels, zero, centre):
    active = [a for a in levels[1] if a != zero]
    left = dict(zip(active, [1, 4, 8, 16, 32, 64], strict=True))
    right = {**left, "a": 2}
    reflected = centre
    if "a" in centre:
        right[centre[1]] = 1
        reflected = ""
    A = rigid(levels, zero, centre, left)
    B = rigid(levels, zero, reflected, right)
    fixed = {"".join(sorted(x + "c")): v for x, v in A.items()}
    for x, v in B.items():
        name = "".join(sorted(swap(x) + "a"))
        cost = {c ^ 3: t for c, t in v.items()}
        assert fixed.setdefault(name, cost) == cost
    return fixed


def domains(levels, incoming, fixed, width=8):
    """Intersect predecessor balls. Carry a lower bound on worst arrival cost."""
    result = fixed.copy()
    for d, group in enumerate(levels):
        used = [next(iter(fixed[x])) for x in group if x in fixed]
        if len(set(used)) != len(used):
            return None
        codes = set(range(1 << width)) - set(used)
        for x in group:
            if x in fixed:
                continue
            possible = dict.fromkeys(sorted(codes), 0)
            for p, _ in sorted(incoming[x], key=lambda pair: len(result[pair[0]])):
                lower = result[p]
                for c in list(possible):
                    q = min((c ^ b).bit_count() + k for b, k in lower.items())
                    if q > d:
                        del possible[c]
                    else:
                        possible[c] = max(q, possible[c])
            if not possible:
                return None
            result[x] = possible
    return result


def encode(levels, incoming, dom):
    """Each mask selects one code and an allowable worst-prefix budget."""
    T = WCNF()
    code = {}
    price = {}

    def one(values):
        if len(values) <= 6:
            for a, b in combinations(values, 2):
                T.append([-a, -b])
        else:
            T.extend(CardEnc.atmost(values, 1, top_id=T.nv).clauses)

    for d, group in enumerate(levels):
        columns = {}
        for x in group:
            row = code[x] = {}
            price[x] = {}
            for c, q in dom[x].items():
                T.nv += 1
                literal = T.nv
                row[c] = literal
                columns.setdefault(c, []).append(literal)
                if q == d:
                    options = {q: literal}
                else:
                    options = {}
                    for k in range(q, d + 1):
                        T.nv += 1
                        options[k] = T.nv
                        T.append([-T.nv, literal])
                    T.append([-literal, *options.values()])
                price[x][c] = options
                for upper, z in options.items():
                    for p, _ in incoming.get(x, ()):
                        supports = [
                            v
                            for b, sub in price[p].items()
                            for u, v in sub.items()
                            if u + (b ^ c).bit_count() <= upper
                        ]
                        T.append([-z, *supports])
            T.append(list(row.values()))
            one(list(row.values()))
        for values in columns.values():
            one(values)

    successors = {}
    for x, arcs in incoming.items():
        for p, j in arcs:
            successors.setdefault(p, {})[j] = x
    for p, r in combinations(sorted(successors), 2):
        common = sorted(code[p].keys() & code[r].keys())
        if not common:
            continue
        for j in sorted(successors[p].keys() & successors[r].keys()):
            a, b = successors[p][j], successors[r][j]
            if len(code[a]) > len(code[b]):
                a, b = b, a
            for c in common:
                for value, v in code[a].items():
                    clause = [-code[p][c], -code[r][c], -v]
                    if value in code[b]:
                        clause.append(code[b][value])
                    T.append(clause)
    return T, code


def reject(data, fixed):
    dom = domains(*data, fixed)
    if dom is None:
        return [0, 0]
    T, _ = encode(*data, dom)
    with Solver(name="cadical195", bootstrap_with=T.hard) as solver:
        assert not solver.solve()
    return [T.nv, len(T.hard)]


def obstruction(branch, global_masks):
    levels = branch[0]
    return {
        "no_idle": {
            pair: reject(branch, single(levels, "", pair))
            for pair in ["", *map("".join, combinations(levels[1], 2))]
        },
        "one_value": {
            z: {
                pair: reject(global_masks, shared(levels, z, pair))
                for pair in [
                    "",
                    *map("".join, combinations([a for a in levels[1] if a != z], 2)),
                ]
            }
            for z in levels[1]
            if z != "a"
        },
    }


def weights(levels, incoming):
    """Reuse an edge once per prefix reaching it and once per stopping suffix."""
    ways = {"": 1}
    stops = {x: 1 for B in levels for x in B}
    for group in levels[1:]:
        for x in group:
            ways[x] = sum(ways[p] for p, _ in incoming[x])
    for group in reversed(levels[1:]):
        for x in group:
            for p, _ in incoming[x]:
                stops[p] += stops[x]
    return {(p, x): ways[p] * stops[x] for x, h in incoming.items() for p, _ in h}


def repeated(levels, incoming, z):
    """A first idle step forces every copy along a common continuation."""
    if not z:
        return set()
    edges = {x: {} for h in levels for x in h}
    for x, h in incoming.items():
        for p, j in h:
            edges[p][j] = x
    todo = [("", z)]
    same = set()
    while todo:
        p, x = todo.pop()
        if (p, x) in same:
            continue
        same.add((p, x))
        todo.extend(
            (edges[p][j], edges[x][j]) for j in edges[x].keys() & edges[p].keys()
        )
    return same


def idle_bounds(levels, incoming, z):
    """Charge every edge except the heaviest eligible idle successor."""
    w = weights(levels, incoming)
    same = repeated(levels, incoming, z)
    forced = dict(same)
    assert len(forced) == len(same)
    assert same <= w.keys()
    free = {}
    mandatory = set()
    for (p, x), cost in w.items():
        anchor = x.replace(z, "") if z else ""
        if (
            (p in forced and forced[p] != x)
            or (not p and x != z)
            or (
                (anchor, x) in same
                and (p, x) not in same
                and (p.replace(z, ""), p) in same
                and (p.replace(z, ""), anchor) in w
            )
        ):
            mandatory.add((p, x))
        else:
            free[p] = max(free.get(p, 0), cost)
    return sum(w.values()) - sum(free.values()), mandatory


def equality_test(data, fixed, width, offset):
    """Can a peak-four direct map attain the free-chain total at this width?"""
    for root in [""] if offset == 0 else ["a", "c"]:
        for chain in ("hm", "hmn"):
            fixed[root + chain] = {next(iter(fixed[root])): 0}
    dom = domains(*data, fixed, width)
    if dom is None:
        return [0, 0, False]
    for x, row in dom.items():
        charge = len(set(x) - set("hmn")) - offset
        dom[x] = {c: charge for c, price in row.items() if price <= charge}
    T, _ = encode(*data, dom)
    with Solver(name="cadical195", bootstrap_with=T.hard) as s:
        return [T.nv, len(T.hard), s.solve()]


def chain_proof(branch, joint):
    levels, incoming = branch
    w = weights(*branch)
    idle = {z: idle_bounds(*branch, z)[0] for z in ["", *levels[1]]}
    _, must = idle_bounds(*branch, "h")
    free = {
        p: {x: w[p, x] for (q, x) in w if p == q and (q, x) not in must}
        for p in ("h", "hm", "hmn")
    }
    assert set(free["h"]) == {"hm"}
    for p in ("hm", "hmn"):
        assert all(
            next(iter(set(x) - set(p))) in levels[1] for x in free[p] if x != "hmn"
        )
    refined = idle["h"] + max(free["hm"].values()) + max(free["hmn"].values())
    bounds = [idle["h"] + free["h"]["hm"], refined, refined - free["hm"]["hmn"]]
    optimum = bounds[-1]
    assert optimum < min(*bounds[:-1], *(v for k, v in idle.items() if k != "h"))
    # Route each present initial segment of the chain first. Check that the
    # identical remaining suffix exists from both the chain and the root.
    plain = {x: "".join(j for j in x if j not in "hmn") for x in ["", *incoming]}
    for x, r in plain.items():
        chain = "".join(j for j in x if j in "hmn")
        assert "hmn".startswith(chain)
        if not r:
            continue
        assert any(
            plain[p] == q and j == k for p, j in incoming[x] for q, k in incoming[r]
        )
    for p, x in w:
        a, b = plain[p], plain[x]
        if a != b:
            assert (a, b) in w and (a, "".join(sorted(a + "h"))) in w
    assert sum(cost for (p, x), cost in w.items() if plain[p] != plain[x]) == optimum
    one = [equality_test(branch, single(levels, "h", ""), n, 0) for n in (9, 10)]
    both = [equality_test(joint, shared(levels, "h", ""), n, 1) for n in (11, 12)]
    assert [a[-1] for a in one] == [a[-1] for a in both] == [False, True]
    return {
        "idle": idle,
        "remaining": free,
        "refinements": bounds,
        "optimum": optimum,
        "branch_9_10": one,
        "shared_11_12": both,
    }
