"""Critical one- and two-error experiments and observed deadlines."""

import argparse
import json
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import combinations, pairwise
from pathlib import Path

from composition.fiftyeight.priority import decode
from composition.fiftynine.coefficient import THREE, TRIPLES, TWO
from composition.fiftyseven.contextdate import SETS, labels

from .polelimit import POWER, SCALE, SITE

U = 1320
DEN = U * SCALE
BIN = Path(__file__).resolve().parents[2] / "artifacts"
PREFIX = [p for p in SETS if p.bit_count() <= 6]
SIZE = [
    sum(1 << j for j, p in enumerate(PREFIX) if p.bit_count() == k) for k in range(7)
]
CLEAR = {t: sum(1 << j for j, p in enumerate(PREFIX) if not t & p) for t in TWO + THREE}
DIAGONAL = {"abc", "def", "ghi"}


def add(a, b):
    return (a[0] + b[0], a[1] + b[1])


def scale(t, n, d=1):
    a, b = t
    return (n * a // d, -((-n * b) // d)) if n >= 0 else (n * b // d, -((-n * a) // d))


def product(x, m):
    return scale(x[0], m), scale(x[1], m)


def load(name="polelimit", part=60):
    return json.loads((BIN / f"campaign{part}" / f"{name}.json").read_text())


def readings(record, key):
    vals = {}
    for h, row in record["choices"][key].items():
        assert row["gap"][0] > SCALE // 10
        cells = {}
        for pair, col, R, _, a3, a4 in row["slopes"]:
            sign = 1 if R[0] > 0 else -1
            g = record["targets"][h][col][1]
            # |G(e) - G(0)| <= 240/(2^42-24) < 10^-9
            y = scale((g[0] - 1000, g[1] + 1000), sign * U)
            r = scale(R, sign)
            assert r[0] > SCALE // 100
            a3, a4 = scale(a3, U), scale(a4, U)
            b3 = scale(r, 1650)
            b4 = scale(r, 450)
            c3 = add(scale(a3, 9, 5), scale(y, -1))
            c4 = scale(add(scale(a4, 231, 5), add(y, scale(a3, -4, 5))), 1, 22)
            cells[pair, col] = [
                (b3, a3),
                (b4, a4),
                (scale(r, 2970), c3),
                (scale(r, 885), c4),
            ]
        vals[h] = cells
    return vals


def traces(record, phase):
    """Expand all relevant linear pieces. Rank-one residues leave a single orbit of winning outputs."""
    allowance = max(x["bounds"][-1] for x in record["lines"].values())
    pad = 1 + 4 * DEN * allowance // (1 << POWER)

    @lru_cache(None)
    def table(key):
        return readings(record, str(phase) + key)

    @lru_cache(None)
    def score(key, part):
        vals = table(key)
        # equalities are proved by matching symbols at zero, functions at nonzero
        symbol = Counter()
        for h, i, n in part:
            t = str(SITE.index(h) % 3) if key[:3] in DIAGONAL else h
            symbol[t] += n * (1650, 450, 2970, 885)[i]
        assert all(v % 6 == 0 for v in symbol.values())
        label = key + "." + ".".join(f"{h}x{v // 6}" for h, v in sorted(symbol.items()))
        options = []
        for pair, col in next(iter(vals.values())):
            value = slope = (0, 0)
            for h, i, n in part:
                b, a = product(vals[h][pair, col][i], n)
                value, slope = add(value, b), add(slope, a)
            options.append((scale(value, 1, 6), scale(slope, 1, 6), pair, col, part))
        return label, options

    def choose(key, parts):
        rows = [score(key, p) for p in parts]
        lead = max(rows, key=lambda y: y[1][0][0][0])[0]
        allrows = [q for name, group in rows if name == lead for q in group]
        lo = max(q[0][0] for q in allrows)
        hi = min(q[0][1] for q in allrows)
        assert lo <= hi
        assert all(q[0][1] + pad < lo for n, g in rows if n != lead for q in g), (
            key,
            lead,
        )
        sides = []
        for sign in (-1, 1):
            bound = max(scale(q[1], sign)[0] for q in allrows)
            live = [q for q in allrows if scale(q[1], sign)[1] >= bound]
            peak = scale((bound, max(scale(q[1], sign)[1] for q in live)), sign)
            assert peak[0] * peak[1] > 0
            sides.append((peak, tuple(q[2:] for q in live)))
        assert lo > DEN // 1000
        return lead, (lo, hi), *sides

    @lru_cache(None)
    def panels(key, s):
        hs = [(h, int(phase == 4 and decode(h) & s != 0)) for h in table(key)]
        a = [((h, i, 6),) for h, i in hs]
        b = [((h, i + 2, 6),) for h, i in hs]
        c = [((h, i + 2 if not i else i, 6 if not i else 12),) for h, i in hs]
        d = [((h, i, 6), (g, j, 6)) for (h, i), (g, j) in combinations(hs, 2)]
        e = [((h, i, 11), (g, j, 1)) for h, i in hs if i for g, j in hs if h != g]
        return [choose(key, x) for x in [a, b, b + d + e, c + d]]

    @lru_cache(None)
    def serve(t, s):
        q = next((x for x in TRIPLES if not t & ~x), 0)
        if not q or s and not q & s:
            return (None,) * 4
        return panels(
            TRIPLES[q] + (labels(q ^ t) if s else "-"), s if phase == 4 else 0
        )

    return {
        s: {t: serve(t, s) for t in (TWO if s else THREE) if not t & s} for s in SETS
    }, pad


def observe(records, index, pad):
    offers = {
        s: {t: row[index] for t, row in group.items()} for s, group in records.items()
    }
    content = defaultdict(set)
    for group in offers.values():
        for q in group.values():
            if q:
                content[q[0]].add(q[1:])
    iv = {
        k: (max(x[0][0] for x in v), min(x[0][1] for x in v))
        for k, v in content.items()
    }
    order = sorted(content, key=iv.get)
    assert all(iv[k][0] <= iv[k][1] for k in order)
    assert all(iv[j][1] + pad < iv[k][0] for j, k in pairwise(order))
    rows = [{"key": k, "cap": iv[k]} for k in order]
    for j, k in enumerate(order):
        for direction, name in ((1, "minus"), (2, "plus")):
            apps = {(q[direction][1], q[direction][0]) for q in content[k]}
            apps = sorted(apps, key=lambda x: x[1], reverse=direction == 1)
            assert all(
                (u[1] < v[0] or v[1] < u[0]) for (_, u), (_, v) in pairwise(apps)
            ), (k, direction, apps)
            rows[j][name] = [
                {
                    "term": term,
                    "slope": s,
                    "clears": s[0] > 0 if direction == 1 else s[1] < 0,
                }
                for term, s in apps
            ]
    rank = {
        k: (
            j + 1,
            {e["term"]: i for i, e in enumerate(rows[j]["minus"])},
            {e["term"]: i for i, e in enumerate(rows[j]["plus"])},
        )
        for j, k in enumerate(order)
    }

    def key(q, d):
        if not q:
            return (0, 0)
        base = rank[q[0]]
        return (base[0], base[d][q[d + 1][1]] if d else 0)

    def cases(group, d):
        done = 0
        for t, q in sorted(group.items(), key=lambda z: key(z[1], d)):
            fresh = CLEAR[t] & ~done
            done |= fresh
            if q and fresh:
                yield key(q, d), fresh, t

    seen = {}
    masks = {}
    for d, name in enumerate(("open", "minus", "plus")):
        cover = defaultdict(dict)
        for s, group in offers.items():
            for (j, w), fresh, t in cases(group, d):
                r = rows[j - 1]
                target = r[name][w] if d else r
                where = PREFIX[(fresh & -fresh).bit_length() - 1]
                witness = [where.bit_count(), labels(s), labels(where), labels(t)]
                if "witness" not in target or witness[0] < target["witness"][0]:
                    target["witness"] = witness
                k = (j, w)
                cover[k][s] = cover[k].get(s, 0) | fresh
        masks[name] = cover
        dates = Counter()
        for (j, w), group in cover.items():
            target = rows[j - 1][name][w] if d else rows[j - 1]
            dates[target["witness"][0]] += 1
            target["counts"] = [
                sum((q & level).bit_count() for q in group.values()) for level in SIZE
            ]
        seen[name] = [1 + sum(dates[t] for t in range(m + 1)) for m in range(7)]
    eq = {"minus": [], "plus": [], "both": []}

    def eqmask(j, name):
        out = {}
        for w, term in enumerate(rows[j - 1][name]):
            if term["clears"]:
                for s, p in masks[name][j, w].items():
                    out[s] = out.get(s, 0) | p
        return out

    for m in range(7):
        bound = sum(SIZE[: m + 1])

        def restrict(b, bound=bound):
            return tuple(sorted((s, p & bound) for s, p in b.items() if p & bound))

        extra = Counter()
        for j, r in enumerate(rows, 1):
            allq = restrict(masks["open"][j, 0])
            cleared = {name: restrict(eqmask(j, name)) for name in ["minus", "plus"]}
            choices = set(cleared.values()) - {(), allq}
            for name, q in cleared.items():
                extra[name] += q in choices
                if m == 6:
                    r[name + "_at_cap"] = (
                        "new" if q in choices else ("after" if q else "before")
                    )
            extra["both"] += len(choices)
        for name, data in eq.items():
            data.append(seen["open"][m] + extra[name])
    assert len(rows) == seen["open"][-1] - 1
    example = decode("adefi")
    offer = {labels(t): key(q, 0)[0] for t, q in offers[example].items()}
    buy = next(
        j
        for (j, _), family in masks["open"].items()
        if family.get(example, 0) & (1 << PREFIX.index(decode("h")))
    )
    pair_bank = {
        labels(t): key(q, 0)[0]
        for s, g in offers.items()
        if s and len(g) == 1
        for t, q in g.items()
    }
    return {
        "steps": rows,
        "seen": seen,
        "include_equality": eq,
        "adefi": offer,
        "h": buy,
        "radius_and_cross": pair_bank,
    }


def run():
    record = load()
    prior = load("coefficient", 59)
    report = {"scale": DEN, "power": POWER, "bill": {}}
    for phase in (3, 4):
        cases, pad = traces(record, phase)
        one = observe(cases, 0, pad)
        assert one["seen"]["open"] == prior[phase - 3]["seen"]
        for q, w in zip(one["steps"], prior[phase - 3]["steps"], strict=True):
            assert (
                q["counts"] == w[-1]
                and q["cap"][0] / DEN >= w[2] - 1e-6
                and q["cap"][1] / DEN <= w[3] + 1e-6
            )
        result = {
            "one": one,
            "together": observe(cases, 1, pad),
            "two": observe(cases, 2, pad),
            "frozen": observe(cases, 3, pad),
        }
        if phase == 3:
            assert result["two"] == result["frozen"]
            del result["frozen"]
        report["bill"][str(phase)] = result
    return report


if __name__ == "__main__":
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--out", type=Path, required=True)
    opt = cli.parse_args()
    opt.out.write_text(json.dumps(run(), sort_keys=True, separators=(",", ":")) + "\n")
