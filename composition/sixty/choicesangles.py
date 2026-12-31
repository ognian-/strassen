"""Loss of an entire clade and disjoint calibrated probes."""

from collections import Counter
from itertools import combinations, product
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ..fiftyeight.choicesreuse import menu
from ..fiftyseven.choicesbase import past
from ..fiftyseven.choicespilots import bill, pilot
from ..fiftysix.anglepick import expose
from ..fiftysix.angleseries import cohort, lv
from .choicesbase import emit


def specialist():
    # Keep the LVIII transform intact. Change only the 16-bit list of
    # allowed damage masks assigned to a single edge.
    src = Path(__file__).with_suffix(".cpp")
    inc = src.parents[1] / "fiftyeight" / "_choicessector.cpp"
    template = inc.read_text().split("int main() {")[0]
    call = "price(pos - L.begin(), q)"
    assert template.count(call) == 1
    return src.read_text().replace(
        "// include transform", template.replace(call, "edge_cost(S, q, L)")
    )


def cuts(L, k):
    clades = [L[i] for i in [0, 1, 2, k]]
    table = []
    for mask in range(16):
        hits = [q for i, q in enumerate(clades) if mask >> i & 1]
        loss = sum(any(v & t == v for t in hits) for v in L)
        disjoint = all(not a & b for a, b in combinations(hits, 2))
        table.append((mask.bit_count(), loss, disjoint))
    return table


def blockers(f, r):
    hits = [k for k in range(1, 16) if not f >> k & 1]
    if not hits:
        return 0, 0, 0
    return (
        min(r[k][0] for k in hits),
        min(r[k][1] for k in hits),
        sum(1 << k for k in hits if r[k][0] == 2 and r[k][2]),
    )


def real():
    raw = []
    plan = []
    old = dict(dict(past(54, "sectors"))["ordered"])
    for j in [276, 277]:
        for i, (z, items) in enumerate(lv.sectors.read(j)):
            for k, (_, (v, _)) in enumerate(items):
                raw.append(" ".join(map(str, [*z[:2], 3 + k, *z[2:]])))
                plan.append([j, i, k, int(v == lv._angles.KEY), z[2:32], z[32:]])
    with TemporaryDirectory() as d:
        src = Path(d) / "sector.cpp"
        src.write_text(specialist())
        exe = Path(d) / "sector"
        check_output(
            ["g++", "-std=c++20", "-O3", "-march=native", str(src), "-o", str(exe)]
        )
        result = check_output([str(exe)], input="\n".join(raw) + "\n", text=True).split(
            "-\n"
        )
    assert result.pop() == ""
    out = []
    witness = {}
    for (j, i, k, key, L, R), values in zip(plan, result, strict=True):
        sides = [cuts(w, k + 3) for w in [L, R]]
        h = common = 0
        total = [0, 0, 0]
        audit = Counter()
        for row in values.splitlines():
            x, a, b, c, d = map(int, row.split())
            h += 1
            common += a >> 3 & 1
            before, after = [], []
            for side, (u, v) in enumerate([(a, c), (b, d)]):
                p = blockers(u, sides[side])
                q = blockers(v, sides[side])
                before.append(p[0])
                after.append(q[:2])
                diff = (p[0], q[0], q[1], int(bool(p[2])), int(bool(q[2])))
                audit[diff] += 1
                witness.setdefault((key, *diff), [j, i, k, side, x, u, v])
            total[0] += before[0] - before[1]
            for t in [0, 1]:
                total[1 + t] += after[0][t] - after[1][t]
        a, b, v = old[j][i]
        assert [h, common, total[0]] == [a, b, v[k]]
        out.append([j, i, k, key, h, common, total, sorted(audit.items())])
    return {"columns": out, "cases": sorted(witness.items())}


def data():
    series = past(56, "angleseries")
    rows = dict(dict(past(54, "sectors"))["ordered"] + series["scores"])
    charts = [[], []]
    choices = cohort()
    assert len({tuple(z) for i, z in choices}) == len(choices)
    audit = []
    with patch.object(lv._angles, "choices", return_value=choices):
        for j, c in series["ordered"]:
            T = set.intersection(*(set(g[-1]) for g in lv._angles.groups(j)))
            s = lv._angles.eligible(choices[(j - 242) // 2][1])
            (t,) = T - {s}
            assert s in T and s & t == 0
            bank = [[[] for _ in range(5)] for _ in range(2)]
            for (_, H), (_, _, values) in zip(lv.sectors.read(j), rows[j], strict=True):
                pos, b = next(
                    (k, u) for k, (v, (m, u)) in enumerate(H) if m == lv._angles.KEY
                )
                assert H[pos][0][3][-1] == s
                r = next(k for k, (v, _) in enumerate(H) if v[3][-1] == t)
                for q, k in enumerate([pos, r]):
                    v = values[k]
                    bank[q][b].append((v > 0) - (v < 0))
            assert bank[0] == c
            for z, k in zip(charts, bank, strict=True):
                z.append((j, k))
            audit.append((j, s, t))
    assert all(x[0] == y[0] - 1 for x, y in zip(audit[::2], audit[1::2]))
    return charts, audit


def deploy(charts, even):
    def both(y):
        if even:
            y = [(j, [z[::2] + z[1::2] for z in c]) for j, c in y]
        return [expose(y[:64], r) for r in range(2)] + [
            expose(y[64:], r) for r in range(2)
        ]

    fixed, other = map(both, charts)
    decide = menu(fixed[:2])
    sample = []
    for a, b in zip(fixed, other, strict=True):
        for x, y in zip(a, b, strict=True):
            fees = [bill(decide(x, i)[0], x, 7) for i in range(12)]
            sample.append((pilot(x) + pilot(y), fees))

    def quote(p):
        def lowest(ids):
            return min((sum(sample[k][1][j] for k in ids), j) for j in range(12))[1]

        seen = {}
        for i, (s, _) in enumerate(sample[:128]):
            seen.setdefault("".join(s[k] for k in p), []).append(i)
        use = {s: lowest(rows) for s, rows in seen.items()}
        fallback = lowest(range(128))
        cost = [0] * 4
        blank = unseen = 0
        for i, (s, f) in enumerate(sample):
            key = "".join(s[k] for k in p)
            cost[i // 64] += f[use.get(key, fallback)] + len(p)
            if i >= 128:
                blank += key.count(".")
                unseen += key not in use
        return [sum(cost[:2]), list(p), cost, blank, unseen, use, fallback]

    which = [range(10), range(10, 20)]
    sets = [{()}]  # A zero-pilot control.
    sets.extend([[(i,) for i in w] for w in which])
    sets.extend([combinations(w, 2) for w in which])
    sets.append(product(*which))
    # Fixed lexicographic tiebreaker even on held profiles.
    return [
        [min(vals), [[p, t] for t, p, *_ in vals]]
        for vals in ([quote(p) for p in candidates] for candidates in sets)
    ]


def run():
    charts, audit = data()
    return {
        "reports": [deploy(charts, b) for b in [False, True]],
        "labels": audit,
        "damage": real(),
    }


if __name__ == "__main__":
    emit(run)
