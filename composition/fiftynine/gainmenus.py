"""Each gain interval is priced on actual prefixes and terminal triples."""

import json
from itertools import combinations, product

from ..fiftyeight.priority import decode
from ..fiftyseven.contextdate import BAD, labels
from .coefficient import THREE

REQUIRES = ("coefficient",)

# Only the largest covered k of each constant regime is needed.

DRAWINGS = {
    (4, 2, 0): ("", "adg aef bcg beh cfi dhi"),
    (4, 2, 2): ("adg bce", "adf agi bce bhi ceh cfi dfg"),
    (4, 4, 2): ("aeg cfi", "abe abh adg bcf chi dfi egh"),
    (4, 5, 0): ("", "abc adg ahi bdf beh cfi cgh"),
    (4, 5, 2): ("adg efi", "abc acd agh bdg beh cef cfi ehi"),
    (4, 9, 3): ("adf beh cgi", "abd acg aeh bch beg cfi dfg ghi"),
    (4, 15, 3): ("bdg cef dhi", "abe aci adg aeh bcf bdh ceg efi ghi"),
    (4, 19, 3): ("adf bgh efi", "abc adf aei agh bdg beh cdh ceg cfi ghi"),
    (4, 21, 3): ("acf bdg efi", "abg aci adh aef bcd beh cef cgh dgi egi fhi"),
    (4, 23, 3): ("aeh bcd fgi", "abe acd afi agh bcg bdh bdi ceh cfi dfg egi fhi"),
    (4, 27, 0): ("", "abc ade afg ahi bdf beh bgi cdi ceg cfh dgh efi"),
    (4, 24, 3): ("abd ceg fhi", "abc abe abg adi afh bdf bhi cdg ceh cfi dhi egi fgh"),
    (4, 25, 3): ("abd ceg fhi", "abe acd adg adh afi bcg bdi bfh ceh cfi efg efi ghi"),
    (4, 26, 3): (
        "abc deg fhi",
        "abe aci adg afh bcd bcf bcg bhi cde chi dhi efi egh fgi",
    ),
    (4, 27, 3): (
        "abc def ghi",
        "abd abg acg aef ahi bcf bch bci bde cde dfh dgi efg efi egh",
    ),
    (3, 2, 0): ("", "abi adg beh cde cfi fgh"),
    (3, 2, 2): ("beh cdf", "abg abi adf beh cdg cfi egh"),
    (3, 25, 3): ("abd ceg fhi", "abc abf ade adg ahi bdh bdi beg cdg ceh cfi egi fgh"),
}


def bank(phase, k, e):
    if (phase, k, e) not in DRAWINGS:
        phase = 4
    x, y = DRAWINGS[phase, k, e]
    return [[decode(v) for v in group.split()] for group in [x, y]]


def lower(requirements):
    m = len(requirements)
    if m % 3 == 1 or m <= 21 or m == 22:
        return (m + 2) // 3
    # In a union of triangles all degrees are even. For any one edge
    # chosen per demand each two odd degrees need another edge.
    mask = 0
    rest = []
    for t in requirements:
        if t in BAD:
            rest.append([t ^ (1 << j) for j in range(9) if t >> j & 1])
        else:
            mask ^= t

    def odd(options):
        x = mask
        for y in options:
            x ^= y
        return x.bit_count()

    return (m + min(map(odd, product(*rest))) // 2 + 2) // 3


def run_level(phase, requests, k):
    pool = {
        p: sum(1 << j for j, t in enumerate(requests) if (t & ~p).bit_count() >= 2)
        for p in THREE
    }
    full = (1 << len(requests)) - 1
    assert full not in pool.values()
    pairs = [p for p in combinations(THREE, 2) if pool[p[0]] | pool[p[1]] == full]
    size = 2 if pairs else 3
    top = next(j for j in (2, 4, 5, 9, 15, 19, 21, 23, 24, 25, 26, 27) if j >= k)
    p, q = bank(phase, top, size)
    assert len(p) == size and all(any(not x & y for x in p) for y in q)
    if k <= 2:
        _, plain = bank(phase, 2, 0)
    elif k == 5:
        _, plain = bank(phase, 5, 0)
    elif k >= 24:
        _, plain = bank(phase, 27, 0)
    else:
        plain = q
    assert len(plain) == lower(requests)
    hits = {
        t: sum(1 << i for i, r in enumerate(requests) if (t & r).bit_count() >= 2)
        for t in THREE
    }
    for terms in (plain, q):
        assert all(any(hits[t] >> i & 1 for t in terms) for i in range(len(requests)))
    checks = 0
    if len(plain) < len(q):
        if k < 6:
            # At the attempted tight count every answer has to hit
            # three demands and there can be no duplicated demand.
            assert len(plain) * 3 == len(requests) and len(plain) + 1 == len(q)

            def possible(opened, groups):
                if not opened:
                    return True
                bit = opened & -opened
                return any(
                    possible(opened ^ mask, groups)
                    for mask in groups
                    if mask & bit and not mask & ~opened
                )

            for x, y in pairs:
                admitted = {
                    v
                    for t, v in hits.items()
                    if v.bit_count() == 3 and (not x & t or not y & t)
                }
                assert not possible(full, admitted)
                checks += 1
        else:
            assert k >= 24 and len(q) == k - 12 + (k == 24)
            # At most two mandatory edge omissions in any choice with
            # the last unmarked line represented by one of its edges.
            missing = 36 - len(requests)
            assert all(
                sum(1 for t in requests if t.bit_count() == 2 and (t >> i) & 1) >= 6
                for i in range(9)
            )
            assert 15 - missing == len(q)
    return {
        "k": k,
        "tests": len(requests),
        "two_parent_options": len(pairs),
        "prices": [size, len(plain), len(q)],
        "parents": list(map(labels, p)),
        "joint": list(map(labels, q)),
        "plain": list(map(labels, plain)),
        "tight_checks": checks,
    }


def run(times, inputs):
    result = []
    for record in json.loads((inputs / "coefficient.json").read_text()):
        menu = record["radius_and_cross"]
        lines = [decode(t) for t, x in menu.items() if not x]
        opened = [
            (x, decode(t)) for t, x in sorted(menu.items(), key=lambda z: z[1]) if x
        ]
        assert len(opened) == 27 and len(lines) == 9
        levels = []
        for k in range(28):
            req = lines + [y for _, y in opened[:k]]
            req += sorted(t for t in BAD if all(x & ~t for x in req))
            levels.append(run_level(record["phases"], req, k))
        result.append(
            {
                "phases": record["phases"],
                "opens": [[x, labels(y)] for x, y in opened],
                "levels": levels,
            }
        )
    return result
