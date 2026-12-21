"""Physical and sorted-role machine sizes under forced viable extensions."""

import operator
from base64 import b64encode
from collections import defaultdict
from functools import lru_cache, reduce
from time import perf_counter
from zlib import compress

from ..twentyseven import rdic as old
from .common import XXV, XXVI, get


def cuts(pred):
    splits, opt = old.engine(pred)

    @lru_cache(None)
    def offers(k):
        out = []
        for x, c in splits(k[0]):
            if c > 65:
                continue
            u, v = old.children(k, x)
            required = [c + max(opt(u, r - 1)[0], opt(v, r)[0]) for r in (0, 1)]
            if required[1] > 65:
                continue
            out.append(
                (
                    x,
                    c,
                    None if old.terminal(u) else u,
                    None if old.terminal(v) else v,
                    *required,
                )
            )
        return out

    return offers, opt


def advance(data, offers, cap, physical):
    levels = [defaultdict(lambda: [0, 0]) for _ in range(45)]
    for i, k, z, o, f in data:
        levels[44][k, i if physical else -1][1] |= 1 << (cap or o[0])
    for n in range(44, 0, -1):
        for (k, i), b in levels[n].items():
            for x, c, u, v, a, h in offers(k):
                for r, t in enumerate((a, h)):
                    if t > 65 or not b[r] >> t:
                        continue
                    new = (b[r] & (-1 << t)) >> c
                    if u:
                        assert r
                        levels[u[0].bit_count()][u, i][0] |= new
                    if v:
                        levels[v[0].bit_count()][v, i][r] |= new
    if physical:
        # The old carrier retaining the original triple gives identical
        # classes to retaining just the nonempty physical menu entries.
        for group in levels:
            assert len(
                {
                    (k[0], tuple((j, v) for j, v in zip(old.TRIPLES[i], k[1:]) if v))
                    for k, i in group
                }
            ) == len(group)
    return {key: v for layer in levels for key, v in layer.items()}


def obstruction(keys, offers, opt):
    # Every mixed pair of histories can be tested using the largest
    # attained zero-reset budget. Adding money cannot remove an available
    # separating command. On the one-reset side retain each budget.
    forced = {}
    tag = set()
    direct = {}
    arcs = 0
    for (k, i), (b0, b1) in keys.items():
        if not b0 or not b1:
            continue
        f0 = opt(k, 0)[0]
        bad = b1 & ((1 << f0) - 1)
        if bad:
            direct[k, i] = bad
            tag.add((k, i))
        for x, c, u, v, t0, t1 in offers(k):
            if t0 > 65 or not b0 >> t0 or not b1 >> t1 or not v:
                continue
            assert not u
            arcs += 1
            if (v, i) in tag:
                tag.add((k, i))
            if (v, i) in forced:
                # The child maximum can exceed the remaining money. Test
                # each pair separately in that case.
                for q in old.positions(b1 & (-1 << t1) & ~bad):
                    child = forced[v, i]
                    if child.get(q - c, 1000) <= b0.bit_length() - 1 - c:
                        bad |= 1 << q
        if bad:
            need = {q: opt(k, 0)[0] for q in old.positions(direct.get((k, i), 0))}
            for x, c, u, v, t0, t1 in offers(k):
                if not v or (v, i) not in forced or t0 > 65:
                    continue
                for q in old.positions(bad & (-1 << t1)):
                    cost = max(t0, c + forced[v, i].get(q - c, 1000))
                    need[q] = min(need.get(q, 1000), cost)
            assert all(need[q] < b0.bit_length() for q in old.positions(bad))
            forced[k, i] = need
    return direct, forced, tag, arcs


def jobs():
    panel = get("rdic", XXV)
    prior = get("rdic", XXVI)
    groups = {}
    for p in (0, 1):
        for t in range(4):
            groups[p, t] = old.parse(panel, prior, p, t)
    return groups, cuts(old.old.masks(panel["keys"]))


def policy(keys, tag, offers, opt):
    # A row serves either both counts or one. Negative arcs encode a
    # terminal answer. The symbol tested is the actual set of addresses.
    states = {}
    ids = {}
    for (k, i), b in keys.items():
        labels = [r for r, z in enumerate(b) if z]
        parts = [[r] for r in labels] if (k, i) in tag else [labels]
        for group in parts:
            j = len(states)
            states[j] = (k, i, tuple(a if r in group else 0 for r, a in enumerate(b)))
            for r in group:
                ids[k, i, r] = j
    lines = []
    n = 0
    for j, (k, i, b) in states.items():
        primary = opt(k, 0 if b[0] else 1)[1]
        line = [*k, i, *b, primary]
        good = False
        for x, c, u, v, a, h in offers(k):
            eligible = [
                (r, (b[r] & (-1 << t)) >> c)
                for r, t in enumerate((a, h))
                if t <= 65 and b[r] >> t
            ]
            if not eligible:
                continue
            if x == primary:
                assert all(not B or ((B >> t) << t) == B for B, t in zip(b, (a, h)))
                good = True
            line.append(x)
            n += 1
            for y, yes in ((u, 1), (v, 0)):
                if y is None:
                    goal = old.children(k, x)[1 - yes]
                    role = next(a_ for a_, w in enumerate(goal[1:]) if w == goal[0])
                    action = role if i < 0 else old.TRIPLES[i][role]
                    line.append(-action - 1)
                else:
                    (target,) = {ids[y, i, r - yes] for r, R in eligible}
                    assert all(not R & ~states[target][2][r - yes] for r, R in eligible)
                    line.append(target)
        assert good and len(line) > 8
        lines.append(" ".join(map(str, line)))
    assert len(lines) == len(keys) + len(tag)
    return {
        "arcs": n,
        "data": b64encode(compress("\n".join(lines).encode("ascii"), 9)).decode(
            "ascii"
        ),
    }


def history(keys, offers, k, i, r, b):
    if k[0].bit_count() == 44:
        assert r == 1 and b == 65
        return [old.TRIPLES.index(tuple(old.positions(((1 << 47) - 1) ^ k[0]))), k]
    for (p, j), limits in keys.items():
        if j != i or p[0] == k[0] or any(x & ~y for x, y in zip(k, p)):
            continue
        for x, c, u, v, a, h in offers(p):
            t = int(u == k)
            if not t and v != k:
                continue
            q = r + t
            if q > 1 or not limits[q] >> (b + c) & 1 or (a, h)[q] > b + c:
                continue
            return history(keys, offers, p, i, q, b + c) + [[x, t, c]]
    raise ArithmeticError("missing prefix")


def extra(keys, offers, opt, direct, forced):
    out = []
    for k, i in sorted(forced.keys() - direct.keys()):
        b0 = keys[k, i][0].bit_length() - 1
        b1 = min(forced[k, i])
        proof = [history(keys, offers, k, i, r, b) for r, b in enumerate((b0, b1))]
        candidates = []
        for x, c, u, v, t0, t1 in offers(k):
            if t0 > b0 or t1 > b1 or (v, i) not in forced:
                continue
            if forced[v, i].get(b1 - c, 1000) <= b0 - c:
                candidates.append([x, c, v, *[opt(v, r)[0] for r in (0, 1)]])
        assert candidates
        out.append([k, i, b0, b1, *[opt(k, r)[0] for r in (0, 1)], proof, candidates])
    return out


def evaluate(data, offers, opt, cap, physical, full=False):
    keys = advance(data, offers, cap, physical)
    direct, forced, tag, n = obstruction(keys, offers, opt)
    assert tag == set(forced)
    z = {
        "observations": len(keys),
        "mixed": sum(bool(a and b) for a, b in keys.values()),
        "common_edges": n,
        "direct": len(direct),
        "forced": len(forced),
        "by_counts": len(tag),
        "states": len(keys) + len(tag),
    }
    if full:
        z.update(
            added=extra(keys, offers, opt, direct, forced),
            table=policy(keys, tag, offers, opt),
        )
    return z


def run(times, inputs):
    started = perf_counter()
    before = get("rdic")
    groups, (offers, opt) = jobs()
    assert before["supports"] == [113, 96, 258]
    for (p, t), rows in groups.items():
        for i, k, z, o, f in rows:
            assert opt(k, 0)[0] == (z[0] if z else old.INFTY)
            assert opt(k, 1)[0] == o[0] <= 65
    times["controls"] = perf_counter() - started
    out = []
    for mode in (False, True):
        started = perf_counter()
        parts = []
        for (p, t), data in groups.items():
            prior = before["panels"][f"{p}_{t}"]
            search = evaluate(data, offers, opt, 65, mode)
            cheap = evaluate(data, offers, opt, 0, mode)
            if not mode:
                assert search["direct"] == prior["all"]["split"]
            assert cheap["forced"] == 0
            parts.append([p, t, len(prior["missed"]), cheap, search])
        data = reduce(operator.iadd, groups.values(), [])
        search = evaluate(data, offers, opt, 65, mode, True)
        cheap = evaluate(data, offers, opt, 0, mode)
        assert cheap["forced"] == 0 and search["direct"] == (240 if mode else 235)
        out.append(
            {"roles": not mode, "profiles": parts, "optimal": cheap, "all": search}
        )
        times["physical" if mode else "role"] = perf_counter() - started
    return {"controls": before["supports"], "panels": out}
