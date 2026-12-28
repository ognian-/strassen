"""LVI. Reprice the minimum-width direct tables and verify their matching duals."""

from collections import defaultdict
from itertools import product

from ..fiftyfive import seedlookup as lv
from ..fortyseven.common import past
from .idleclocks import P, ideals

# Potentials are for cost changes from the LV assignment.
CERT = [
    [
        {
            "abdf": 4,
            "abfj": 4,
            "adef": 8,
            "adfh": 12,
            "adfk": 4,
            "adfg": 4,
            "aehm": 8,
            "aeik": 1,
            "aekl": -8,
            "ahmn": 4,
            "defi": 6,
            "dfhm": 4,
            "dfko": 6,
        },
        {
            "1": -8,
            "3": -4,
            "5": -4,
            "9": -4,
            "17": -12,
            "33": -4,
            "65": -4,
            "80": -4,
            "81": -8,
            "128": -6,
            "129": -1,
            "160": -6,
        },
    ],
    [
        {
            "abcdf": 4,
            "abcel": -20,
            "abcfj": 4,
            "acdfh": 4,
            "acdfg": 4,
            "adefl": 6,
            "adfko": 6,
        },
        {"5": -4, "9": -4, "17": -4, "33": -4, "259": -6, "323": -6},
    ],
]


def placements(old, common):
    H, _, _ = ideals()
    width = old["width"]
    labels = dict(
        zip(
            "abcdefghijklmno",
            [20, 21, 23, 25, 27, 30, 32, 35, 38, 42, 44, 45, 49, 53, 55],
            strict=True,
        )
    )
    table = {(v, i): w for v, i, w in old["table"]}
    swaps = {269: 261, 261: 269} if common else {99: 97, 97: 99, 94: 92, 92: 94}

    def pi(t):
        return swaps.get(t, t)

    steps = {(pi(v), i): pi(w) for (v, i), w in table.items()}
    assert len(steps) == len(table)
    visits = defaultdict(list)
    last = {}
    fixed = {}
    total = 0
    updates = {}
    for d, level in enumerate(H):
        seen = {}
        for seed, word in product((0, 1), level):
            physical = "ac"[1 - seed]
            current = old["start"][seed]
            bill = 0
            for j, x in enumerate(word):
                k = lv.swap(x) if seed else x
                addr = current, labels[k]
                value = table[addr]
                assert steps[pi(current), labels[k]] == pi(value)
                if j < 3:
                    assert pi(value) == value
                    fixed[addr] = value
                physical = "".join(sorted(physical + k))
                name = physical if common else "".join(sorted(word))
                if j == 3 and (not seed or common):
                    visits[name].append((addr, bill))
                    assert last.setdefault(name, value) == value
                bill += (pi(current) ^ pi(value)).bit_count()
                current = value
            total += bill
            assert bill <= d
            assert seen.setdefault(pi(current), physical) == physical
            if pi(current) != current:
                updates[physical] = [current, pi(current)]

    U, V = CERT[int(common)]
    columns = {int(c): v for c, v in V.items()}
    assert max(columns.values()) <= 0
    feasible = 0
    for name, h in visits.items():
        for c in range(1 << width):
            charge = 0
            for addr, bill in h:
                x = addr[0]
                cost = (c ^ x).bit_count()
                if cost + bill > 4 or fixed.get(addr, c) != c:
                    break
                charge += cost - (last[name] ^ x).bit_count()
            else:
                feasible += 1
                assert charge >= U.get(name, 0) + columns.get(c, 0)
    assert set(U) <= set(visits)
    dual = sum(U.values()) + sum(V.values())
    assert total == old["total"] + dual * (1 if common else 2)
    return {
        "price": total,
        "dual": dual,
        "moves": updates,
        "graph": [len(steps), len(visits), feasible],
    }


def paths():
    # A return at a joint triple forces a competing equality after five steps.
    g, _one, _common, L, R, _M = lv.panel()
    names = g.letter

    def end(w):
        s = start
        for j in w:
            s = g.next[s][names[swap(j)]]
        return s

    out = []
    for seed, (start, swap) in enumerate([(L[""], lambda x: x), (R[""], lv.swap)]):
        for z, p in [("e", "i"), ("h", "m"), ("k", "o")]:
            roots = {x for x, v in P.items() if not v} - {z}
            cases = [
                (t, x + y)
                for x, y in [("e", "i"), ("h", "m"), ("k", "o")]
                if x != z
                for t in sorted(roots - {x})
            ]
            cases += [("d", "fg"), ("f", "dg"), ("b", "fj"), ("f", "bj")]
            for t, u in cases:
                assert end(t + u + z + p) == end(z + t + p + u)
                assert end(u[0] + z + p)
            # If the other branch's simple letter at e uses the wrong bit.
            if z in "hk":
                assert end("ael" + z + p) == end(z + "a" + p + "el")
            out.append([seed, z, len(cases)])
    return out


def run(times, inputs):
    record = past(55, "seedlookup")
    return {
        "persistent": placements(record["persistent"], False),
        "shared": placements(record["shared"], True),
        "paths": paths(),
    }
