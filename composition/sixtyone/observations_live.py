"""Nonterminal dependency, two independent gates, and a delayed shared bit."""

from collections import Counter
from itertools import product

from ..fiftyfive.contingent import difference
from ..fiftyseven.choicesbase import past
from ..sixty.observations_live import classify
from .observations import emit


def degree(B):
    return max(i.bit_count() for i, c in enumerate(difference(B)) if c)


def direct(e):
    # First the actual chosen gate, then a different live controller restricted
    # to the two paid suffix scripts and skip. All external inputs precede it.
    F = e["bills"]
    costs = e["frozen_suffix"][2]
    base = e["bills"][:8]
    d = [tuple([0] + [z - x for z in v]) for x, v in zip(base, costs, strict=True)]
    assert len(set(d)) == 1 and d[0][1] != d[0][2]
    lists = e["incoming_type"]
    assert len(set(lists)) == 8
    groups = [[i for i in range(16) if lists[i % 8] == j] for j in range(8)]

    def bill(m):
        return F + [x + d[i % 8][m[lists[i % 8]]] for i, x in enumerate(F)]

    fixed = [bill([i] * 8) for i in range(3)]
    joint = [
        max(range(3), key=lambda j, i=i: (-1) ** (1 + i.bit_count()) * d[i][j])
        for i in range(8)
    ]
    joint = [joint[lists.index(j)] for j in range(8)]
    joint = bill(joint)
    assert all(degree(b) == 4 and not difference(b)[-1] for b in fixed + [joint])
    assert all(not difference(b)[23] for b in fixed)
    assert difference(joint)[23] == 4 * (max(d[0]) - min(d[0]))
    return {
        "predecessors": e["ids"],
        "gates": [e["slot"], e["frozen_suffix"][0]],
        "delta": d[0],
        "groups": groups,
        "fixed": fixed,
        "joint": joint,
        "contrast": difference(joint)[23],
    }


def copies(a, b):
    # Six independent edits, then the two enables. The second site's policy
    # can use one bit sent before the first gate, without seeing either enable.
    rows = []
    for j in range(8):
        items = [b["bills"][j], *b["actual_bills_by_rank"][j]]
        rows.append((min(items), max(items)))
    x, y = a["incoming_type"], b["incoming_type"]
    parity = {v: i.bit_count() % 2 for i, v in enumerate(x)}
    local = []
    shared = []
    for m in range(256):
        i = m & 7
        j = m >> 3 & 7
        first = a["bills"][i + 8 * (m >> 6 & 1)]
        local.append(first + b["bills"][j + 8 * (m >> 7)])
        q = parity[x[i]] ^ (j.bit_count() % 2)
        shared.append(first + (rows[j][1 - q] if m >> 7 else b["bills"][j]))
    assert len(set(product(x, y))) == 64
    gain = 4 * sum(r - l for l, r in rows)
    assert (
        degree(local) == 4 and degree(shared) == 7 and difference(shared)[191] == gain
    )
    return {
        "first": a["slot"],
        "second": b["slot"],
        "fees": rows,
        "bit": sorted(parity.items()),
        "local": local,
        "shared": shared,
        "seventh": gain,
    }


GROUP = [10854, 11319, 11754]
CORE = (5461, 1, 5460, 5121)
OUT = sorted([(4369, 1, 4368, 4097), (1285, 1, 1284, 1025), (85, 1, 84, 1)])
# Local counts, first input ID, first script. One row per source subset.
DATA = [
    (167, 29, 59),
    (307, 50, 102),
    (307, 50, 102),
    (195, 37, 87),
    *[(335, 58, 130)] * 4,
]


def certificate():
    from ..fiftyfour._components import subset

    answer = []
    for marks, (size, first, site) in zip(subset(GROUP), DATA, strict=True):
        tag = 10854 if 10854 in marks else -1
        answer.append(
            [
                marks,
                size,
                (CORE, tag),
                [tuple(range(first, first + 8))],
                list(range(site, site + 3)),
                [((z, tag), []) for z in OUT],
            ]
        )
    return answer


def cold():
    """Independent root-to-leaf verification of the saved census, if desired."""
    from ..fiftyfour._components import pieces, subset
    from ..fiftyfour._rdic import Catalogue, Trial
    from ..fiftysix._incoming import scopes

    answer = []
    for sub, g, *_ in pieces(Catalogue({})):
        if g != GROUP:
            continue
        for marks in subset(g):
            v = Trial(sub, marks)
            _, _, S, U = scopes(v)
            for a, row in zip(v.snap, U, strict=True):
                if row != (1, 2, 4):
                    continue
                sites = sorted(v.cone[a] - {a})
                assert set(sites) == {y for y, *_ in v.edges[a]}
                answer.append(
                    [
                        marks,
                        len(v.trials),
                        a,
                        list(S[a]),
                        [i for i, o in enumerate(v.trials) if o[0] == a],
                        [(z, [q for q, *_ in v.edges[z]]) for z in sites],
                    ]
                )
    assert answer == certificate()


def run():
    grades = Counter()
    census = certificate()
    counts = past(56, "jointread")["groups"]
    for group, n, rows in counts:
        d = classify(rows)
        if d.get("further", 0):
            assert group == GROUP and d["further"] == len(census)
            assert sum(r[1] for r in census) == n
        grades.update(d)
    assert grades == past(60, "observations_live")["marked"]
    a, b = past(55, "contingent")["examples"]
    return {
        "first": direct(a),
        "second": direct(b),
        "coupled": [copies(a, b), copies(b, a)],
        "exception": census,
        "scopes": dict(grades),
    }


if __name__ == "__main__":
    emit(run)
