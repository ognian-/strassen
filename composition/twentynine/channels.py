"""Rejection, reset and damaged late channels."""

from collections import Counter
from functools import cache
from itertools import combinations

from ..twentyeight import dispatch as d
from ..twentyeight import harmonics as h
from .common import old


def targets():
    # Up to four words. The distance sum over three words is at most 2n.
    codes = {1: [0], 2: [0, 7], 3: [0, 7, 25], 4: [0, 7, 25, 30]}
    for k, W in codes.items():
        balls = [
            w ^ x for w in W for x in [0, *[1 << i for i in range(max(W).bit_length())]]
        ]
        assert len(balls) == len(set(balls))
    results = {}
    for label, q in old("targets").items():
        rows = [{tuple(a): t for a, t in r} for r in q["rows"]]
        letters = {a for r in rows for a in r}
        assert len({tuple(sorted(r.items())) for r in rows}) == len(rows)

        def allowed(group, k):
            return all(len({rows[i].get(a, -1) for i in group}) <= k for a in letters)

        def solve(k):
            # For action at most four colors by the prior proper coloring.
            if k == 1:
                return [[i] for i in range(len(rows))]
            if allowed(range(len(rows)), k):
                return [list(range(len(rows)))]
            order = sorted(
                range(len(rows)),
                key=lambda i: -sum(len(rows[i].keys() & r.keys()) for r in rows),
            )

            def visit(groups, m):
                if sum(map(len, groups)) == len(rows):
                    return groups
                i = order[sum(map(len, groups))]
                for j in range(min(m, len(groups) + 1)):
                    trial = [v[:] for v in groups]
                    if j == len(groups):
                        trial.append([])
                    trial[j].append(i)
                    if allowed(trial[j], k) and (z := visit(trial, m)):
                        return z

            return next(
                z for m in range(2, max(q["static"]) + 2) if (z := visit([], m))
            )

        policies = []
        for k in codes:
            z = solve(k)
            assert all(allowed(g, k) for g in z)
            policies.append([k, len(z), z if 1 < len(z) < len(rows) else []])
        results[label] = [len(rows), len(q["residuals"]), policies]
    return dict(codes=codes, results=results)


def reset():
    tab = old("dispatch")
    cells = d.get("dispatch", d.XXIV)["cells"]
    widths = tab["costs"]

    @cache
    def depth(edits):
        return (len(d.groups([[v[t] for t in edits] for v in cells])) - 1).bit_length()

    output = []
    cases = [
        dict(d=d0, options=[x] + [x | 1 << j for j in range(9)])
        for x, _, d0, *other in d.get("dispatch", d.XXVI)["rows"]
        if d0 != other[-1]
    ]
    for demand, size, count, policies in tab["results"]:
        w = [r for r in cases if not demand or demand == r["d"]]
        allowed = []
        for mask in range(1, 1024):
            if all(
                depth(
                    tuple(
                        sorted({x for j, x in enumerate(r["options"]) if mask >> j & 1})
                    )
                )
                <= r["d"]
                for r in w
            ):
                allowed.append(mask)
        assert d.partitions(set(allowed), 10)[:2] == (size, count)

        @cache
        def choose(m, k, reset):
            if not k:
                return (0, 0, ()) if not m else (9999, 9999, ())
            if m.bit_count() < k:
                return (9999, 9999, ())
            vals = []
            for a in allowed:
                if a & m != a or not a & m & -m:
                    continue
                h, w, t = choose(m ^ a, k - 1, reset)
                b = a & ~1 if reset else a
                z = (
                    1
                    if not b
                    else widths[b.bit_length() - 1]
                    if b.bit_count() == 1
                    else 512
                )
                vals.append((max(h, z), w + z * a.bit_count(), (a, *t)))
            return min(vals, default=(9999, 9999, ()))

        out = []
        for k, width, v, t in policies:
            assert choose(1023, k, False) == (width, v, tuple(t))
            out.append([k, *choose(1023, k, True)])
        output.append([demand, out])
    return output


def hidden():
    panel = h.get("harmonics", h.XXVI)["wire"]
    weights = Counter(x[0] for x in panel["rows"])
    lo = h.lattice(6)[0]
    totals = Counter()
    example = {}
    for k, group in enumerate(panel["groups"]):
        f = set(group)
        ans = {m: h.menu(m, f, lo) for m in f}
        fut = {m: tuple(ans.get(m | x) for x in lo[1:]) for m in f}
        for z, options in h.arrivals(6, ans).items():
            for (m, a), (n, b) in combinations(options, 2):
                if ans[m] != ans[n]:
                    continue
                totals["same"] += weights[k]
                if fut[m] == fut[n]:
                    continue
                totals["split"] += weights[k]
                j = next(j for j, (x, y) in enumerate(zip(fut[m], fut[n]), 1) if x != y)
                kind = (
                    "departure" if None in [fut[m][j - 1], fut[n][j - 1]] else "inside"
                )
                totals[kind] += weights[k]
                example.setdefault(
                    kind, [k, z, m, a, n, b, ans[m], j, fut[m][j - 1], fut[n][j - 1]]
                )
    return dict(total=totals, examples=example)


def run(times, inputs):
    return dict(targets=targets(), dispatch=reset(), harmonics=hidden())
