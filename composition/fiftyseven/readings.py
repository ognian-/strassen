"""Transfer a compulsory disclosure between an edit script and a stock word."""

from collections import Counter
from itertools import combinations

from ..fiftysix import thirdloan as t
from ..fortyseven.common import get
from .groups import calendar, compact

REQUIRES = ("groups",)


def order_mark(w, observed, date, anchors):
    left = "".join(q for q in w[:date] if q in observed)
    right = "".join(q for q in w[date:] if q in observed)
    if anchors == 1:
        return left + right
    if anchors == 2:
        return right + left
    if anchors == 3:
        return left + "|" + right
    u = left + right
    return min((u[i:] + u[:i] for i in range(len(u))), default="")


def cuts(orders, date):
    groups = t.classes(orders)
    letters = sorted(min(orders))
    prices = []
    for anchors in range(4):
        # If the complete cycle fails, forgetting more names cannot help.
        def fit(names, k=anchors):
            read = {}
            for j, G in enumerate(groups):
                for w in G:
                    q = order_mark(w, names, date, k)
                    if read.setdefault(q, j) != j:
                        return False
            return True

        witness = None
        if fit(letters):
            for r in range(len(letters) + 1):
                sets = ["".join(S) for S in combinations(letters, r) if fit(S)]
                if sets:
                    witness = [r, len(sets), min(sets)]
                    break
        prices.append(witness)
    pairs = []
    for a, b in combinations(letters, 2):
        varying = len({w.index(a) < w.index(b) for w in orders}) > 1
        swap = any(a + b in w and w.replace(a + b, b + a) in orders for w in orders)
        pairs.append([a + b, varying, swap])
    # Any oriented cyclic record on >=3 letters changes on each adjacent
    # exchange of two of those letters.
    variable = [v for v, a, b in pairs if a]
    frozen = [v for v, a, b in pairs if a and not b]
    codes = [sorted({"".join(sorted(w[:date])) for w in G}) for G in groups]
    common = [
        sorted(
            {"".join(str(int(w.index(a) < w.index(b))) for a, b in frozen) for w in G}
        )
        for G in groups
    ]
    return {
        "size": compact(orders),
        "markers": codes,
        "frozen": frozen,
        "values": common,
        "swaps": len(variable) - len(frozen),
        "cyclic": prices,
    }


def varying(A, B):
    # At a vertex in the intersection one may choose the other public
    # date before the next swap. The same date has to work at both ends.
    parts = t.classes(A) + t.classes(B)
    sizes = []
    while parts:
        z = parts.pop()
        while any(g & z for g in parts):
            hit = next(g for g in parts if g & z)
            parts.remove(hit)
            z = z | hit
        sizes.append(len(z))
    return {
        "both": compact(A & B),
        "either_vertex": compact(A | B),
        "switch": sorted(sizes),
    }


def prices(mark, F):
    paths = calendar(mark, F + 3)
    known = [{w for w, q in paths.items() if q[d] < F} for d in range(7)]
    balanced = [
        {
            w
            for w, q in paths.items()
            if not any((a in w[:d]) != (b in w[:d]) for a, b in ("01", "23", "45"))
        }
        for d in range(7)
    ]
    groups = known[2]
    assert groups == balanced[2] == set(calendar(mark, F + 1))
    exact = sorted({v[2] for v in paths.values()})
    return {
        "cut": [compact(z) for z in known],
        "balanced": [compact(z) for z in balanced],
        "classes": cuts(groups, 2),
        "at_four": cuts(balanced[4], 4),
        "joint": varying(balanced[2], balanced[4]),
        "bills": [
            [k, *compact({w for w, v in paths.items() if v[2] == k})] for k in exact
        ],
    }


def stock():
    out = []
    seen = None
    for key, k, j, h, d, g, params in t.cases():
        if key not in (508, 539):
            continue
        _, original, _ = t.walks(k, h, d, g, params, False)
        if key == 508:
            app = t.exterior(k, h, d, g, params)
            assert not app[-1]
            out.append([j, app, compact(original)])
            continue
        m, paths, _ = t.walks(k, h, d, g, params, True)
        values = {2873145, 2868793}
        slices = [
            {w for w, v in paths.items() if values.isdisjoint(v[d][2])}
            for d in range(9)
        ]
        full = {w for w, v in paths.items() if v[3][2] == (2672147,)}
        assert len(paths) == 176
        # Determine the two read coordinates by summing signed incidences.
        effects = {
            x: [
                int(z[4] == q) if z[1] == 2 else -int(z[2] == q) for q in sorted(values)
            ]
            for x, z in m.items()
        }
        for w, v in paths.items():
            first = Counter(v[0][2])
            for i, (_, _, owed) in enumerate(v):
                for r, b in enumerate(sorted(values)):
                    assert first[b] + sum(effects[c][r] for c in w[:i]) == owed.count(b)
        seen = {
            "control": compact(original),
            "paid": compact(paths),
            "bit": [compact(A) for A in slices],
            "classes": cuts(slices[2], 2),
            "full": cuts(full, 3),
            "joint": varying(slices[2], slices[4]),
            "incidence": effects,
        }
    assert out and seen
    return {"earlier": out, "signed": seen}


def run(times, inputs):
    z = get("groups", inputs)["schedules"][0]
    return {"edits": prices(z["marks"], z["excess"]), **stock()}
