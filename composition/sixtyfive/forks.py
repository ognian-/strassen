"""Two and more braid decisions with arbitrary intervening purchases."""

from functools import cache
from itertools import combinations

from ..sixtyfour.guards import gallery
from ._write import emit


def masks(columns, n):
    # For each possible context, all minimizers at every starting state
    out = {}
    for cols, w in columns.items():

        def at(row):
            a = min(row)
            return sum(1 << j for j, t in enumerate(row) if t == a)

        out.setdefault(tuple(map(at, zip(*cols, strict=True))), w)

    @cache
    def failure(S):
        for v, w in out.items():
            b = -1
            for i in S:
                b &= v[i]
            if not b:
                return w

    bad = []
    for k in range(2, n + 1):
        for x in combinations(range(n), k):
            if any(set(z[0]) <= set(x) for z in bad):
                continue
            u = failure(x)
            if u is not None:
                bad.append([x, u])

    def split(k, groups, i):
        if i == n:
            return groups
        for j in range(min(k, len(groups) + 1)):
            if j == len(groups):
                r = split(k, groups + [(i,)], i + 1)
            else:
                g = groups[j] + (i,)
                if failure(g) is not None:
                    continue
                r = split(k, groups[:j] + [g] + groups[j + 1 :], i + 1)
            if r:
                return r

    return {
        "obstructions": bad,
        "number": len(out),
        "classes": next(z for k in range(1, n + 1) if (z := split(k, [], 0))),
    }


def solve(g, k):
    t = g["transitions"]
    n = len(t)

    def pre(v, w):
        for a in w[::-1]:
            v = tuple(v[y] + c for r in t for y, c in [r["st".index(a)]])
        return v

    def close(f):
        queue = list(f)
        for q in queue:
            for a in "st":
                z = tuple(pre(v, a) for v in q)
                if z not in f:
                    f[z] = (a + f[q][0],) + f[q][1:]
                    queue.append(z)

    f = {((0,) * n,): ("",)}
    close(f)
    sizes = [len(f)]
    for _ in range(k):
        f = {
            tuple(pre(v, a) for a in ("sts", "tst") for v in q): ("",) + w
            for q, w in f.items()
        }
        close(f)
        sizes.append(len(f))
    out = masks(f, n)
    out["sizes"] = sizes
    out["diagonal_failures"] = [
        w
        for cols, w in f.items()
        if any(min(r[0], r[-1]) > min(r) for r in zip(*cols, strict=True))
    ][:1]
    out["myopic"] = []
    for cols, w in f.items():
        if k != 2:
            continue
        L, R = [pre((0,) * n, w[0] + a) for a in ("sts", "tst")]
        for i, r in enumerate(zip(*cols, strict=True)):
            if (L[i] - R[i]) * (min(r[:2]) - min(r[2:])) < 0:
                out["myopic"] = [i, w, L[i], R[i], r]
                return out
    return out


def run():
    g = gallery()
    return {
        f"{m}_{k}": solve(g["whole_" + m], k)
        for m in ("open", "home", "all")
        for k in (1, 2, 3)
    }


if __name__ == "__main__":
    emit(run)
