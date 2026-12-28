"""LVI. Weighted reports illuminate two different mandatory omissions."""

from collections import Counter, defaultdict
from functools import reduce
from itertools import combinations
from operator import xor

from ..fiftyfive import seedlookup as lv

P = {
    "a": "",
    "b": "",
    "d": "",
    "e": "",
    "f": "",
    "h": "",
    "k": "",
    "g": "df",
    "i": "e",
    "j": "bf",
    "l": "ae",
    "m": "h",
    "n": "m",
    "o": "k",
}


def ideals():
    H = [[""]]
    fees = []
    incoming = defaultdict(set)
    for d in range(1, 5):
        row = [
            w + x
            for w in H[-1]
            for x, p in P.items()
            if x not in w and set(p) <= set(w)
        ]
        fee = Counter()
        for v in row:
            for i, x in enumerate(v):
                p = "".join(sorted(v[:i]))
                fee[p, x] += 1
                incoming["".join(sorted(p + x))].add((p, x))
        H.append(row)
        fees.append(fee)
    return (
        H,
        fees,
        (
            [sorted({"".join(sorted(v)) for v in row}) for row in H],
            {x: sorted(L) for x, L in incoming.items()},
        ),
    )


def lower(w, z, other=" "):
    if not z:
        spare = {}
        for (p, j), val in w.items():
            if p:
                spare[p] = max(spare.get(p, 0), val)
        return sum(w.values()) - sum(spare.values())
    save = {}
    for (p, j), val in w.items():
        # Apart from z itself an idle edge is impossible when it has a
        # parallel copy along an ideal that can still insert z.
        if j == z or (z in p and any(z in P[x] for x in p + j)):
            if p == z and j == other:
                continue
            save[p] = max(save.get(p, 0), val)
    return sum(w.values()) - sum(save.values())


def construction(left, right, whole):
    local = {j: 1 << i for i, j in enumerate("abdfhkmogj")}
    local.update(l=local["g"], n=local["g"])
    route = {}
    for x, m in left.items():
        bits = reduce(xor, (local.get(j, 0) for j in x), 0)
        route[0, m] = bits
        route[1, right[lv.swap(x)]] = 1023 ^ bits
    global_code = {j: 1 << i for i, j in enumerate("abcdfghjklmo")}
    global_code["n"] = global_code["g"]
    common = {
        m: reduce(xor, (global_code.get(j, 0) for j in x), 0) for x, m in whole.items()
    }
    return route, common


def double():
    # The four fresh axes after an omitted two-step chain.
    rows = []
    for z in "ehk":
        roots = {x for x, q in P.items() if not q} - {z}
        private = sorted((P[x], x) for x in "imogj" if set(P[x]) <= roots)
        assert len(private) == 4
        checks = []
        for (u, p), (v, q) in combinations(private, 2):
            ordinary = set(u + v)
            assert len(ordinary) <= 3
            checks.append(["".join(sorted(ordinary)), p, q])
        rows.append([z, checks])
    return rows


def run(times, inputs):
    H, fees, abstract = ideals()
    g, one, common, left, right, whole = lv.panel()
    assert abstract == one
    keep, fold = construction(left, right, whole)
    a = lv.replay(g, True, keep, 10)
    b = lv.replay(g, False, fold, 12)
    assert a["total"] == 2 * 5895 and b["total"] == 11959
    r, s = lv.words(one, common, left, right, whole)

    def pair(code, two):
        out = []
        for i in [0, 1]:
            last = 0
            flags = 0
            for j in ("", "e", ("ei" if i == 0 else "el")):
                X = (left if i == 0 else right)[j]
                c = code[(i, X) if two else X]
                if j:
                    flags += (last ^ c).bit_count()
                last = c
            out.append(flags)
        return out

    old = [pair(r, True), pair(s, False)]
    assert old == [[1, 1], [1, 1]]
    assert pair(keep, True) == [0, 0] and pair(fold, False) == [0, 1]
    direct = {
        z: [sum(len(v) - len(set(z) & set(v)) for v in row) for row in H[1:]]
        for z in ("hmn", "ei", "ko")
    }
    raw = {}
    for z in ["", *one[0][1]]:
        target = {"h": "m", "e": "i", "k": "o"}.get(z, " ")
        raw[z] = [lower(f, z, target) for f in fees]
        if z in "ehk" and z:
            raw[z + "?"] = [lower(f, z) for f in fees]
    assert all(
        all(x >= y for x, y in zip(V, direct["hmn"], strict=True))
        for z, V in raw.items()
        if z != "h?"
    )
    assert min(sum(raw[z]) for z in ["", *one[0][1]]) == 5910
    return {
        "lower": raw,
        "direct": direct,
        "forced": double(),
        "slope_previous": old,
        "new": [{k: v for k, v in x.items() if k != "table"} for x in [a, b]],
    }
