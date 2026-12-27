"""One contingent physical patch on the two original LIV triples."""

from collections import Counter
from itertools import combinations

from ..fiftyfour._components import pieces, subset
from ..fiftyfour._rdic import Catalogue, Trial, counts, improve, packed, paint, patches
from ..fiftyfour.common import past
from ..fiftyfour.rdic import SPECIAL
from ..thirtyone.rdic import solve


def difference(y):
    delta = list(y)
    i = 1
    while i < len(delta):
        for j in range(len(delta)):
            if j & i:
                delta[j] -= delta[j ^ i]
        i *= 2
    return delta


def controls(src):
    # Rebuild the 350 settings including packet contracts, against all old menus.
    prec = past(54, "patchclosure")
    count = 0
    for (sub, g, _, _), control in zip(pieces(src), prec["groups"], strict=True):
        assert g == control["group"]
        for m, q in zip(subset(g), control["settings"], strict=True):
            assert list(m) == q["marked"]
            t = Trial(sub, m)
            assert len(t.trials) == q["size"][0]
            count += len(t.trials)
    assert count == 161178
    out = []
    for i in SPECIAL:
        t = Trial(src, (i,))
        hist = Counter(
            t.evaluate([j], require_same=True)[1] for j in range(len(t.trials))
        )
        row = next(r for r in past(54, "rdic")["cases"] if r["selected"] == [i])
        assert dict(hist) == dict(row["history"])
        out.append([i, t.bill, len(t.trials), sorted(hist.items())])
    return {"fixed": count, "named": out}


def run(times, inputs):
    paint.cache_clear()
    src = Catalogue(times)
    v = Trial(src, ())
    # Use the whole 44,653-key graph once to register the immutable inputs.
    bound = {}
    cache = {}

    def audit(ids, key, choose):
        table = {v.trials[i][0]: v.trials[i][1] for i in ids}
        stats = []
        record = []

        def action(a, g, adj, c):
            C = improve(g, adj, c).copy()
            if a in table:
                assert tuple(g) == v.snap[a][0] and table[a] in patches(adj, C)
                C.update(table[a])
            if a == key:
                opts = patches(adj, C)
                bills = [sum(counts(packed(g, C | dict(x)))) for x in opts]
                j = choose(tuple(g), opts)
                record.append((tuple(g), opts, bills, sum(counts(packed(g, C))), j))
                if j is not None:
                    C.update(opts[j])
            B = packed(g, C)
            assert all(C[j] != C[h] for j in C for h in adj[j])
            stats.append(sum(counts(B)))
            return C

        z = solve(
            full,
            src.offers,
            src.opt,
            optimize=action,
            boundary=bound,
            coloring_cache=cache,
        )
        assert len(stats) == 233 and z["width"] == 44931
        assert len(record) == 1
        return sum(stats), record[0]

    from ..fiftyfour._rdic import merge

    full = merge(src.keys, ())
    assert len(full) == 44653
    out = []
    for pos, (names, slot) in enumerate([((75, 135, 176), 862), ((21, 100, 274), 984)]):
        key = v.trials[slot][0]
        hub = [i for i, t in enumerate(v.trials) if t[0] == key]
        assert hub == list(range(slot, slot + len(hub)))
        assert len(v.cone[key]) == 2
        terminal = next(a for a in v.cone[key] if a != key)
        assert not v.edges[terminal]
        tables = []
        rows = []
        types = {}
        unpatched = []
        refusals = []
        ids = []
        for m in range(8):
            group = tuple(i for j, i in enumerate(names) if m >> j & 1)
            ids.append(group)
            incoming = {a: r.copy() for a, r in v.sent.items()}
            changed = {v.trials[i][0]: v.trials[i][1] for i in group}
            b = 0
            for addr in v.snap:
                packet = tuple(sorted(set.union(*incoming[addr].values())))
                t, adj, C, B, w = paint(v.bad[addr], packet)
                if addr in changed:
                    assert t == v.snap[addr][0] and changed[addr] in patches(adj, C)
                    B = packed(t, C | dict(changed[addr]))
                    w = sum(counts(B))
                if addr == key:
                    g = t
                    opts = patches(adj, C)
                    cost = [sum(counts(packed(g, C | dict(x)))) for x in opts]
                    base = w
                b += w
                dest = v.send(addr, B)
                for x, *_ in v.edges[addr]:
                    incoming[x][addr] = dest[x]
            assert v.evaluate(group, require_same=True) == (v.extra, b)
            refusals.append(v.evaluate((*group, slot), require_same=True) is None)
            unpatched.append(b)
            typ = types.setdefault(g, len(types))
            if typ == len(tables):
                tables.append(
                    {"incoming": g, "offers": opts, "local": cost, "original": base}
                )
            assert tables[typ]["offers"] == opts and tables[typ]["local"] == cost
            rows.append(typ)

        # Re-evaluate the residual node separately for every current menu entry.
        # It is a sink, but the incoming union still has to be formed.
        def allcost(group, idx, terminal=terminal, tables=tables, key=key):
            table = {v.trials[i][0]: v.trials[i][1] for i in group}
            incoming = {a: r.copy() for a, r in v.sent.items()}
            fixed = 0
            for a in v.snap:
                if a == terminal:
                    continue
                g = tuple(sorted(set.union(*incoming[a].values())))
                t, _, col, B, b = paint(v.bad[a], g)
                if a in table:
                    assert g == v.snap[a][0]
                    B = packed(g, col | dict(table[a]))
                    b = sum(counts(B))
                if a == key:
                    assert t == tables[idx]["incoming"]
                    version = col
                    continue
                fixed += b
                dest = v.send(a, B)
                for x, *_ in v.edges[a]:
                    incoming[x][a] = dest[x]
            answer = []
            for opt, local in zip(
                tables[idx]["offers"], tables[idx]["local"], strict=True
            ):
                packet = v.send(
                    key, packed(tables[idx]["incoming"], version | dict(opt))
                )[terminal]
                g = tuple(
                    sorted(set.union(*(incoming[terminal] | {key: packet}).values()))
                )
                t, _, _, U, b = paint(v.bad[terminal], g)
                assert len(U) == len(v.snap[terminal][3])
                answer.append(fixed + local + b)
            return answer

        total = [allcost(G, i) for G, i in zip(ids, rows, strict=True)]
        assert all(len(t) == len(hub) for t in total)
        # Two actual ranks, ties resolved in favor of the smaller rank.
        pairs = Counter()
        examples = {}
        for i, j in combinations(range(len(hub)), 2):
            t = [min(x[i], x[j]) for x in total]
            p = [j if x[i] > x[j] else i for x in total]
            a = difference(t)[7] - difference(unpatched)[7]
            key2 = (
                a,
                len(set(p)),
                any(x[i] > x[j] for x in total) and any(x[i] < x[j] for x in total),
            )
            pairs[key2] += 1
            if key2 not in examples:
                examples[key2] = [i, j, p, t]
        # Positive: explicit backup against the changed input. Negative: one
        # corrected corner for the quadratic prediction, using the list alone.
        code = (
            [int(x != rows[0]) for x in rows]
            if not pos
            else [int(x == rows[7]) for x in rows]
        )
        choices = [[0, 1], [4, 0]][pos]
        selected = [choices[k] for k in code]
        assert not pos or code == [0] * 7 + [1], (rows, code)
        assert refusals == [False] + [True] * 7
        remote = {g: selected[rows.index(i)] for g, i in types.items()}
        active = []
        for m, G in enumerate(ids):
            b = total[m][selected[m]]
            if m == 7:
                audited, (_, _, _, _, j) = audit(
                    G, key, lambda g, p, remote=remote: remote[g]
                )
                assert selected[m] == j and audited == b
            active.append(b)
        cube = unpatched + active
        assert difference(cube)[-1] == (-1 if not pos else 1)

        # A separate two-offer action with both original contracts, after the
        # first local read. The trial order and address are public.
        def frozen_pair(key=key, names=names):
            seen = False
            sensitive = set.union(*(v.cone[v.trials[g][0]] for g in names))
            for a in v.snap:
                if a == key:
                    seen = True
                if not seen or sensitive & v.cone[a]:
                    continue
                choices = [j for j, t in enumerate(v.trials) if t[0] == a]
                for i, j in combinations(choices, 2):
                    if v.evaluate([i]) != v.evaluate([j]):
                        return [i, j]
            raise AssertionError

        old = frozen_pair()
        joint = []
        for g in ids:
            pair = [v.evaluate([*g, q], require_same=True) for q in old]
            assert all(x and x[0] == v.extra for x in pair)
            joint.append([x[1] for x in pair])
        frozen = unpatched + [z[t] for z, t in zip(joint, code, strict=True)]
        assert all(
            not difference(unpatched + [q[j] for q in joint])[-1] for j in (0, 1)
        )
        assert difference(frozen)[-1]
        assert all(len({q["offers"][j] for q in tables}) == 1 for j in choices)
        out.append(
            {
                "frozen_suffix": [
                    old,
                    v.trials[old[0]][0],
                    joint,
                    difference(frozen)[-1],
                ],
                "ids": names,
                "site": key,
                "slot": slot,
                "width": 44931,
                "fixed_refused": refusals,
                "lists": tables,
                "incoming_type": rows,
                "actual_bills_by_rank": total,
                "cheaper_histogram": sorted(pairs.items()),
                "cheaper_examples": sorted(examples.items()),
                "controller": choices,
                "branch": code,
                "bills": cube,
                "coefficients": difference(cube),
            }
        )
    fixed = controls(src)
    return {"controls": fixed, "registered": len(v.trials), "examples": out}
