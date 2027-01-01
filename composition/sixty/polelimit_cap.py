"""Price a cap announced after the first actual purchase."""

import argparse
import json
from functools import lru_cache
from itertools import combinations
from pathlib import Path

from composition.fiftyeight.priority import decode
from composition.fiftynine.coefficient import THREE, TWO
from composition.fiftynine.gainmenus import bank
from composition.fiftyseven.contextdate import BAD, labels

from .polelimit_front import load

ALL = 511
PART = [
    (p, q, ALL ^ p ^ q)
    for p, q in combinations(sorted(THREE), 2)
    if not p & q and q < (ALL ^ p ^ q)
]
assert len(PART) == 280


def edges(t):
    return [e for e in TWO if not e & ~t]


def least(x):
    return (x & -x).bit_length() - 1


def price_order(program):
    return [decode(t) for t, x in sorted(program.items(), key=lambda z: z[1]) if x]


def schedules():
    table = load("polelimit_front")
    return {
        p: price_order(table["bill"][str(p)]["one"]["radius_and_cross"]) for p in (3, 4)
    }


def q6():
    E = [x for x in TWO if x < 64]
    data = {0: ()}
    for t in (t for t in THREE if t < 64):
        m = sum(1 << E.index(j) for j in edges(t))
        for k, r in list(data.items()):
            if k | m not in data or len(data[k | m]) > len(r) + 1:
                data[k | m] = r + (t,)
    assert len(data) == 6115
    edge = {e: 0 for e in E}
    size = [0] * 7
    panels = []
    for mask, terminals in data.items():
        covered = 0
        for t in terminals:
            covered |= t
        if covered & 7 != 7 and covered & 56 != 56:
            continue
        code = 1 << len(panels)
        panels.append(terminals)
        for i, e in enumerate(E):
            if mask >> i & 1:
                edge[e] |= code
        for i in range(len(terminals), 7):
            size[i] |= code
    return panels, size, edge


PANELS, SIZE, EDGE = q6()


@lru_cache(None)
def component(p, q):
    basis = [1 << i for t in (p, q) for i in range(9) if t >> i & 1]
    trans = {x: sum(b for i, b in enumerate(basis) if x >> i & 1) for x in range(64)}
    return {trans[m]: bits for m, bits in EDGE.items()}, trans


def questions(opens, k):
    fixed = [e for e in TWO if e not in opens[k:]]
    return fixed + [x for x in sorted(BAD) if all(j & ~x for j in fixed)]


def clauses(part, requests):
    components = [component(part[i - 2], part[i - 1]) for i in range(3)]

    def event(field, b):
        if b not in BAD:
            return field.get(b, 0)
        x, y, z = edges(b)
        return field.get(x, 0) | field.get(y, 0) | field.get(z, 0)

    return [tuple(event(field, b) for field, _ in components) for b in requests]


def decode_panel(part, indices):
    return [
        [component(part[i - 2], part[i - 1])[1][t] for t in PANELS[index]]
        for i, index in enumerate(indices)
    ]


def solve(terms, price):
    forced = [SIZE[-1]] * 3
    common = []
    for t in terms:
        if t.count(0) == 2:
            i = next(i for i, v in enumerate(t) if v)
            forced[i] &= t[i]
        else:
            common.append(t)
    minimum = [next(i for i, y in enumerate(SIZE) if y & x) for x in forced]
    common.sort(
        key=lambda t: (
            3 - t.count(0),
            sum((x & y).bit_count() for x, y in zip(t, forced, strict=True)),
        )
    )

    def assign(active, idx):
        for j in range(idx, len(common)):
            term = common[j]
            if any(not x & ~y for x, y in zip(active, term, strict=True)):
                continue
            for i in range(3):
                if not (v := active[i] & term[i]):
                    continue
                ans = assign(active[:i] + (v,) + active[i + 1 :], j + 1)
                if ans:
                    return ans
            return None
        return tuple(map(least, active))

    a, b, c = minimum
    for i in range(a, min(6, price - b - c) + 1):
        for j in range(b, min(6, price - i - c) + 1):
            k = price - i - j
            if k > 6:
                continue
            ans = assign(
                (forced[0] & SIZE[i], forced[1] & SIZE[j], forced[2] & SIZE[k]), 0
            )
            if ans:
                return ans
    return None


def policies(part, opens, levels, extras=None, mandatory=None):
    basis = [component(part[i - 2], part[i - 1]) for i in range(3)]

    def allowance(owner, edge, k):
        table, _ = basis[owner]
        if edge in BAD:
            x, y, z = edges(edge)
            return table.get(x, 0) | table.get(y, 0) | table.get(z, 0)
        if part[owner] & edge:
            return 0
        if edge not in opens[k:]:
            return table[edge]
        # At a closed pair the owner must still be able to leave one endpoint free.
        v = 0
        for t, a in table.items():
            if t & edge:
                v |= a
        return v

    def cost(v, i=None, t=None):
        slots = mandatory.get((i, t), SIZE) if mandatory else SIZE
        return next((j for j, y in enumerate(slots) if v & y), 100)

    allreq = sorted(TWO) + sorted(BAD)
    alternatives = {
        t: {
            i: tuple(allowance(i, t, k) for k, _ in levels)
            for i in range(3)
            if (part[i] & t).bit_count() <= int(t in BAD)
        }
        for t in allreq
    }
    if extras:
        alternatives.update(extras)
    todo = sorted(
        alternatives, key=lambda x: (len(alternatives[x]), x in BAD, x in opens)
    )
    focus = {}

    def step(state, r):
        if r == len(todo):
            if mandatory:
                return True
            return focus.copy(), [
                decode_panel(part, [least(SIZE[cost(z[t])] & z[t]) for z in state])
                for t in range(len(levels))
            ]
        edge = todo[r]
        for i, v in alternatives[edge].items():
            active = tuple(a & b for a, b in zip(state[i], v, strict=True))
            if not all(active):
                continue
            if any(
                cost(active[t], i, t)
                + cost(state[i - 2][t], (i - 2) % 3, t)
                + cost(state[i - 1][t], (i - 1) % 3, t)
                > price
                for t, (_, price) in enumerate(levels)
            ):
                continue
            focus[edge] = i
            out = step(state[:i] + (active,) + state[i + 1 :], r + 1)
            if out:
                return out
        return None

    return step(((SIZE[-1],) * len(levels),) * 3, 0)


def installed(opens):
    from itertools import product

    part, leaves = bank(4, 27, 3)
    groups = [[t for t in leaves if not t & p] for p in part]
    assert list(map(len, groups)) == [5] * 3
    requests = list(opens) + [t for t in TWO if t not in opens] + sorted(BAD)
    full = (1 << len(requests)) - 1
    optional = (1 << 27) - 1
    local = []
    for group in groups:
        rows = []
        for mask in range(32):
            panel = [t for j, t in enumerate(group) if mask >> j & 1]
            hard = sum(
                1 << j
                for j, t in enumerate(requests)
                if any((t & x).bit_count() >= 2 for x in panel)
            )
            weak = sum(1 << j for j, t in enumerate(opens) if any(t & x for x in panel))
            rows.append((hard, weak, len(panel), panel))
        cover = rows[-1][0]
        local.append([(a, b & cover, n, p) for a, b, n, p in rows])
    masks = [[] for _ in range(28)]
    for triple in product(*local):
        (a, d, na, _), (b, e, nb, _), (c, f, nc, _) = triple
        if a | b | c | d | e | f != full:
            continue
        missed = full ^ (a | b | c)
        last = least(missed) if missed else 27
        assert not missed & ~optional
        masks[last].append((na + nb + nc, triple))
    costs = [min(c for m in masks[k:] for c, t in m) for k in range(28)]
    levels = [(k, v) for k, v in enumerate(costs) if k == 27 or costs[k + 1] > v]

    def seek(idx, state):
        if idx == len(levels):
            return state, []
        k, p = levels[idx]
        for group in masks[k:]:
            for n, m in group:
                if n != p:
                    continue
                shape = tuple(
                    (a | (b & ~((1 << k) - 1))) & z
                    for (a, b, _, _), z in zip(m, state, strict=True)
                )
                if shape[0] | shape[1] | shape[2] != full:
                    continue
                out = seek(idx + 1, shape)
                if out:
                    owners, drawings = out
                    return owners, [[q[-1] for q in m]] + drawings
        return None

    result = seek(0, (full,) * 3)
    if result:
        bits, panels = result
        owners = {
            t: next(i for i, v in enumerate(bits) if v >> j & 1)
            for j, t in enumerate(requests)
        }
        return levels, (owners, panels)
    return levels, None


def validate(part, opens, levels, result):
    owners, drawings = result
    assert len(owners) == 45 and len(drawings) == len(levels)
    for (k, price), menus in zip(levels, drawings, strict=True):
        assert sum(map(len, menus)) <= price
        assert all(
            m in THREE and not (m & p)
            for p, row in zip(part, menus, strict=True)
            for m in row
        )
        for t, i in owners.items():
            assert t in BAD or not t & part[i]
            assert any(
                (q & t).bit_count() >= 1 + (t not in opens[k:]) for q in menus[i]
            )
    return {
        "parents": list(map(labels, part)),
        "owners": {labels(t): i for t, i in owners.items()},
        "tags": [
            [k, [list(map(labels, row)) for row in menus]]
            for (k, price), menus in zip(levels, drawings, strict=True)
        ],
    }


def opposition(opens):
    def feasible(i, k, p, t):
        part = PART[i]
        req = clauses(part, questions(opens, k))
        alt = clauses(part, [t])[0]
        assert t not in opens[k:]
        return [
            labels(part[j])
            for j, v in enumerate(alt)
            if v and solve(req + [tuple(x * int(j == h) for h, x in enumerate(alt))], p)
        ]

    v = [
        i
        for i, part in enumerate(PART)
        if solve(clauses(part, questions(opens, 9)), 8)
        and solve(clauses(part, questions(opens, 19)), 10)
    ]
    assert v == [18, 38, 40, 60]
    out = []
    for j, w in zip(v, ["ad", "eg", "ab", "ad"], strict=True):
        a, b = (feasible(j, k, p, decode(w)) for k, p in ((9, 8), (19, 10)))
        assert a and b and not set(a) & set(b)
        out.append([list(map(labels, PART[j])), w, a, b])
    return out


def remove_five(opens):
    # The first two doubled plateaux are already impossible together.
    profiles = [
        [(4, 8), (15, 9), (21, 11), (25, 13), (27, 15)],
        [(9, 8), (15, 10), (21, 11), (25, 13), (27, 15)],
    ]
    survivors = []
    for levels in profiles:
        active = list(range(280))
        counts = []
        for k, p in levels:
            req = questions(opens, k)
            active = [i for i in active if solve(clauses(PART[i], req), p)]
            counts.append(len(active))
        assert not any(policies(PART[j], opens, levels) for j in active)
        survivors.append([levels, counts, [list(map(labels, PART[j])) for j in active]])
    return survivors


def public(phase, opens):
    bounds = {
        1: (0, [(27, 15)]),
        2: (0, [(19, 11), (27, 15)]),
        3: (12, [(15, 9), (23, 12), (27, 15)]),
        6: (
            21 if phase == 4 else 110,
            [(4, 8), (9, 9), (15, 10), (21, 11), (25, 13), (27, 15)],
        ),
        0: (12, [(2, 6), (27, 15)]),
    }
    out = {}
    for m, (j, levels) in bounds.items():
        out[str(m)] = validate(PART[j], opens, levels, policies(PART[j], opens, levels))
    return out


def run():
    data = load("polelimit_front")
    prior = load("gainmenus", 59)
    opens = schedules()
    report = {
        "local_outcomes": len(PANELS),
        "opposition": opposition(opens[4]),
        "laws": {},
    }
    for phase, x in opens.items():
        kmax = [4, 9, 15, 19, 21, 23, 25, 26, 27]
        assert [prior[phase - 3]["levels"][k]["prices"][-1] for k in kmax] == list(
            range(7, 16)
        )
        assert all(
            price_order(r["radius_and_cross"]) == x
            for r in data["bill"][str(phase)].values()
        )
        levels, res = installed(x)
        assert [p for k, p in levels] == list(range(10, 16))
        result = {
            "order": list(map(labels, x)),
            "five_tag_filter": remove_five(x),
            "policy": public(phase, x),
            "installed": validate(bank(4, 27, 3)[0], x, levels, res),
        }
        report["laws"][str(phase)] = result
    assert all(set(opens[4][:k]) == set(opens[3][:k]) for k in (9, 19))
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
