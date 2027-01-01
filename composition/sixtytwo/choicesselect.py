"""Pay to stop a signed preview selectively before committing to an instrument."""

from ..sixtyone.choicesorient import bill, data, expose, menu, past, pilot
from ._write import emit


def sign_classes(old, charts, even):
    def ordered(L):
        return [(i, [z[::2] + z[1::2] for z in c]) for i, c in L] if even else L

    decide = menu([expose(ordered(old[0][:64]), r) for r in range(2)])
    panels = []
    for group in [
        [a[:64] for a in old],
        *[[list(h.items())[lo:hi] for h in charts] for lo, hi in [(0, 16), (16, 20)]],
    ]:
        for o in range(2):
            views = [expose(ordered(L), o) for L in group]
            panels.append(
                [
                    (
                        pilot(x) + pilot(y),
                        [bill(decide(x, i)[0], x, 7) for i in range(12)],
                    )
                    for x, y in zip(*views, strict=True)
                ]
            )
    old_rows = panels[0] + panels[1]

    def pick(rows):
        return min((sum(f[i] for s, f in rows), i) for i in range(12))

    fallback = pick(old_rows)[1]

    def fit(i, dynamic):
        tree = {}
        for x in sorted({s[i] for s, f in old_rows}):
            training = [row for row in old_rows if row[0][i] == x]
            cost, model = pick(training)
            options = [(cost, -1, {"": model}, model)]
            if dynamic:
                for j in range(20):
                    if i // 10 == j // 10:
                        continue
                    p = {
                        y: pick([r for r in training if r[0][j] == y])
                        for y in sorted({s[j] for s, f in training})
                    }
                    options.append(
                        (
                            len(training) + sum(a for a, b in p.values()),
                            j,
                            {y: b for y, (a, b) in p.items()},
                            model,
                        )
                    )
            tree[x] = min(options)
        out = []
        for panel in panels:
            fee = blank = n = unknown = 0
            for s, f in panel:
                _, j, choose, default = tree.get(s[i], (0, -1, {}, fallback))
                key = "" if j < 0 else s[j]
                unknown += key not in choose
                blank += int(s[i] == ".") + int(key == ".")
                n += j >= 0
                fee += 1 + int(j >= 0) + f[choose.get(key, default)]
            out.append([fee, n, blank, unknown])
        return [out[0][0] + out[1][0], i, tree, out]

    baseline = [[sum(f[fallback] for s, f in p), len(p)] for p in panels]
    result = [
        min(fit(i, d) for i in I)
        for d in (False, True)
        for I in (range(10), range(10, 20))
    ]
    print(
        even, baseline, [(a, b, [u[0] for u in v]) for a, b, t, v in result], flush=True
    )
    return {"control": baseline, "plans": result}


def run():
    measurements = past(61, "choicesangles")
    old, _ = data()
    charts = [{}, {}]
    for j, u, h, g, t, left, right, v in measurements["paired"]:
        charts[h].setdefault(j, [[] for _ in range(5)])[g].append((v > 0) - (v < 0))
    panels = [measurements["targeted"][h] for h in ["historic", "prospective"]] + [
        past(61, "choicesreturn")["observations"]
    ]
    results = []
    for rows in panels:
        costs = []
        for g in (0, 1):
            trials = []
            for j in range(1, 8):
                bad = [
                    k
                    for k, (*_, m, a, b) in enumerate(rows)
                    if bool(m >> 8 & 1 and m >> j & 1) != (a[g] != b[g])
                ]
                charges = sum(1 + (m >> 8 & 1) for *_, m, a, b in rows)
                trials.append([charges + 10 * len(bad), j, len(bad), charges])
            costs.append(trials)
        results.append(costs)
    return {
        "survival": results,
        "signs": [sign_classes(old, charts, v) for v in [False, True]],
    }


if __name__ == "__main__":
    emit(run)
