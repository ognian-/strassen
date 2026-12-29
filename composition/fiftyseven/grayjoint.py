"""A signed face and an invertible report on the same input word."""

from collections import Counter
from itertools import combinations

from ..fortyseven.common import get
from .grayfaces import expand, faces, inverse, table

REQUIRES = ("grayfaces", "northface")


def fresh(y, axes, j, terms):
    out = []
    for b, t in enumerate(y):
        h = sum(1 << k for k, u in enumerate(axes) if b >> u & 1)
        out.append(t ^ ((sum((h & m) == m for m in terms) & 1) << j))
    return out


def restore(y, n, w, record):
    # Lexicographically pair unmatched inputs and reports conditional on
    # every unedited bit. Minimize the number of touched inputs.
    axes, ext, j, _other = record[:4]
    axismask = sum(1 << t for t in axes)
    goal = {
        b: int(b & axismask == axismask)
        for b in range(1 << n)
        if (b & ~axismask) == ext
    }
    changes = []
    for r in range(w):
        for otherbits in combinations([i for i in range(w) if i != j], r):
            mask = sum(1 << i for i in (*otherbits, j))
            groups = {}
            for i, t in enumerate(y):
                groups.setdefault(t & ~mask, []).append(i)
            f = y.copy()
            changed = 0
            ok = True
            for key, ids in groups.items():
                # Keep every constrained record that already fits.
                old = {y[t] for t in ids}
                available = {t for t in range(1 << w) if t & ~mask == key}
                wrong = []
                for b in ids:
                    if b in goal:
                        if y[b] >> j & 1 == goal[b]:
                            available.remove(y[b])
                        else:
                            wrong.append(b)
                for b in wrong:
                    q = [t for t in available if t >> j & 1 == goal[b]]
                    if not q:
                        ok = False
                        break
                    t = min(q, key=lambda x: (x in old, x))
                    f[b] = t
                    available.remove(t)
                if not ok:
                    break
                moved = []
                for b in ids:
                    if b in goal:
                        continue
                    if y[b] in available:
                        available.remove(y[b])
                    else:
                        moved.append(b)
                for b in moved:
                    t = min(available)
                    f[b] = t
                    available.remove(t)
                changed += len(wrong) + len(moved)
            if ok:
                assert len(set(f)) == len(f) and all(
                    f[b] >> j & 1 == v for b, v in goal.items()
                )
                assert sum(a != b for a, b in zip(f, y, strict=True)) == changed
                changes.append([changed, otherbits, f])
        if changes:
            cost, paid, f = min(changes)
            return [
                r,
                len(changes),
                cost,
                paid,
                [[i, t] for i, t in enumerate(f) if y[i] != t],
                inverse(f, n, w),
            ]
    raise AssertionError


def run(times, inputs):
    result = {}
    script = get("northface", inputs)["script"]
    for key, panel in get("grayfaces", inputs).items():
        unit, extra = map(int, key.split("/"))
        row = panel["first"]
        n = row["n"]
        w = n + extra
        y = table(n, unit, extra)
        stats = Counter()
        winner = None
        raw = None
        for axes, x, j, v in faces(n, w, y, 5):
            terms = [u for u, b in enumerate(expand(v.copy())[:-1]) if b]
            C = fresh(y, axes, j, terms)
            deficits = len(C) - len(set(C))
            stats[len(terms), deficits] += 1
            if not deficits:
                t = [len(terms), axes, x, j, terms]
                if winner is None or t < winner:
                    winner = t
            for A in combinations(range(5), 3):
                z = 31 ^ sum(1 << a for a in A)
                steps = []
                for i, _, effects in script:
                    h = z | sum(1 << a for b, a in enumerate(A) if i >> b & 1)
                    steps.append(v[h])
                if raw is None and steps == [t[2][2][0] for t in script]:
                    raw = [axes, x, j, A, steps]
        assert bool(raw) == bool(row["uncorrected"][-1])
        if winner:
            _a, J, _e, j, L = winner
            winner.append(inverse(fresh(y, J, j, L), n, w))
        best = []
        for r in row["inverse"]:
            J, x, j, L = r[:4]
            C = fresh(y, J, j, L)
            repaired = [u | ((v >> j & 1) << w) for u, v in zip(C, y, strict=True)]
            best.append(
                [
                    J,
                    x,
                    j,
                    len(C) - len(set(C)),
                    inverse(repaired, n, w + 1),
                    restore(y, n, w, r),
                ]
            )
        result[key] = {
            "hist": [[*k, v] for k, v in sorted(stats.items())],
            "bijective": winner,
            "best": best,
            "raw": raw,
        }
    return result
