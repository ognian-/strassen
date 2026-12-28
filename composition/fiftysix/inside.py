"""Public prefix minima with prescribed packets at arbitrary chronological positions."""

from collections import Counter
from itertools import combinations
from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftyfour.common import past


def instance():
    data = past(54, "maskreplay")
    axes = data["axes"]
    deny = {x: b for x, _, _, b in data["packets"]}
    labels = {x: 1 << i for i, x in enumerate(sorted(deny))}
    assert len(labels) == 52
    cost = Counter({tuple(s): v for s, v in data["coefficients"]})
    words = []

    def visit(i, m, blocked, score, w, bits):
        words.append((m, score, bits, w))
        for j in range(i, len(axes)):
            for x in axes[j]:
                if not (blocked >> x) & 1:
                    delta = (
                        cost[x,]
                        + sum(cost[t, x] for t in w)
                        + sum(cost[s, t, x] for s, t in combinations(w, 2))
                    )
                    visit(
                        j + 1,
                        m | 1 << j,
                        blocked | deny[x],
                        score + delta,
                        w + (x,),
                        bits | labels[x],
                    )

    visit(0, 0, 0, 0, (), 0)
    words.sort()
    assert len(words) == 72270 and len({m for m, *_ in words}) == 412
    return axes, words


def ask(axes, words):
    # The free address is chosen against one disclosed later packet.
    S = {x: v for _, v, _, x in words if len(x) == 2}
    best = {}
    histogram = Counter()

    def save(kind, regret, tag):
        if kind not in best or regret > best[kind][0]:
            best[kind] = [regret, tag]

    for i, X in enumerate(axes):
        for j, Y in enumerate(axes):
            if i == j:
                continue
            R = [[S.get(tuple(sorted((x, y)))) for x in X] for y in Y]
            cases = [
                (y, r)
                for y, r in zip(Y, R, strict=True)
                if any(v is not None for v in r)
            ]
            if not cases:
                continue
            fee = []
            names = []
            for y, row in cases:
                m = min(v for v in row if v is not None)
                fee.append([v - m if v is not None else 10000 for v in row])
                names.append(y)

            def value(a, b, fee=fee):
                return max(min(r[a], r[b]) for r in fee)

            small, k = min((value(k, k), k) for k in range(len(X)))
            jump, a, b = min(
                (value(a, b), a, b) for a in range(len(X)) for b in range(a, len(X))
            )
            assert jump <= small
            tags = [
                i,
                j,
                X,
                names,
                [[v if v < 10000 else None for v in row] for row in fee],
                [X[a], X[b]],
                [int(row[b] < row[a]) for row in fee],
            ]
            if small == 10000:
                histogram["infeasible"] += 1
                if jump < 10000:
                    save("restored", jump, tags)
            else:
                histogram["strict" if jump < small else "tie"] += 1
                save("drop", small - jump, [*tags, X[k], small, jump])
    return {"pairs": dict(histogram), "services": best}


def results(words):
    w = [x for _, _, _, x in words]
    with TemporaryDirectory() as d:
        path = Path(d) / "cuts"
        check_call(
            [
                "cc",
                "-O3",
                "-std=c17",
                "-Wall",
                "-Wextra",
                Path(__file__).with_name("_inside.c"),
                "-o",
                path,
            ]
        )
        out = check_output(
            [path], text=True, input="".join(f"{m} {v} {b}\n" for m, v, b, _ in words)
        )
    cuts = {}
    totals = {}
    for line in out.splitlines():
        h, q, p, num, *data = map(int, line.split())

        def entry(k, data=data):
            value, i, a, c = data[4 * k : 4 * k + 4]
            return [value, w[i], a, c]

        if p == -1:
            upper, high, lower = map(entry, range(3))
            assert lower[0] <= upper[0] <= high[0]
            totals[h, q] = [lower, upper, high]
        else:
            assert p + q < 7
            a, b, c = map(entry, range(3))
            c.append(w[data[-1]])
            cuts[h, q, p] = [num, a, b, c]
    return cuts, totals


def run(times, inputs):
    axes, words = instance()
    cuts, totals = results(words)
    old = past(55, "partialtail")
    for (h, q), (n, r) in old["at_cut"]:
        base = cuts[h, q, 0]
        assert n == base[0] and [v for v, _ in r] == [v[0] for v in base[1:]]
    return {
        "cuts": sorted(cuts.items()),
        "all": sorted(totals.items()),
        "ask": ask(axes, words),
    }
