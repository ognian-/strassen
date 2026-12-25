"""Two fixed origins, every common start and one redirected transition."""

from collections import Counter
from functools import cache
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..fortyeight.fold import BITS, ORDERS, intersections, replay
from .common import old, past


def walker(H, cells, limit=None):
    @cache
    def conflict(u, v):
        return next((i for i, r in enumerate(cells) if not r[u] & r[v]), None)

    def visit(origins, cut=frozenset()):
        by = {}

        def add(i, t, w):
            r = by.setdefault(i, {})
            if t in r:
                return
            r[t] = w
            if len(r) == 1:
                return
            if len(r) == 2:
                j = conflict(t, next(iter(r)))
            else:
                j = next(
                    (k for k, u in enumerate(intersections(r, cells)) if not u), None
                )
            if j is not None:
                return (
                    i,
                    tuple(sorted(r)),
                    j,
                    max(0, max(map(len, r.values())) - 2),
                    sorted({p for a in r.values() for p in a}),
                )

        seen = set()
        todo = []
        for x, s in origins:
            for a, b in ORDERS:
                y, i = x, s
                w = ()
                for e in (a, b):
                    if v := add(i, y, w):
                        return v
                    u = (i, BITS.index(e))
                    if u in cut:
                        break
                    y, i, w = y | e, H[i][u[1]], (*w, u)
                else:
                    if (i, y) not in seen:
                        seen.add((i, y))
                        todo.append((i, y, w))
        for i, y, w in todo:
            if v := add(i, y, w):
                return v
            if limit is not None and len(w) >= limit + 2:
                continue
            for j, e in enumerate(BITS):
                p = H[i][j], y | e
                if (i, j) not in cut and p not in seen:
                    todo.append((*p, (*w, (i, j))))
                    seen.add(p)
        return None

    return visit


def cuts(H, cells, target, limit=5):
    # If two initializers both fail, deleting an arc must hit both
    # failures. If only one fails, it must hit that one. If both succeed,
    # use a path conflict on their union.
    walk = walker(H, cells, limit)
    depths = Counter()

    def checked(*args):
        R = walk(*args)
        if R:
            depths[R[-2]] += 1
        return R

    base = []
    valid = []
    for x in (0, target):
        cert = [checked([(x, s)]) for s in range(len(H))]
        valid.append([i for i, z in enumerate(cert) if not z])
        base.append([set(c[-1]) if c else None for c in cert])

    @cache
    def single(x, s, t):
        return checked([(x, s)], {t}) is None

    hits = Counter()
    best = []
    for i, A in enumerate(base[0]):
        for j, B in enumerate(base[1]):
            pair = [(0, i), (target, j)]
            if A is not None and B is not None:
                K = A & B
            else:
                K = A or B or set(checked(pair)[-1])
            for t in sorted(K):
                hits[0] += 1
                if (A and not single(0, i, t)) or (B and not single(target, j, t)):
                    continue
                hits[1] += 1
                if not checked(pair, {t}):
                    best.append([i, j, t])
    return valid, hits, best, depths


def run(times, inputs):
    it = iter(old("fold")["feasible"])
    cells = past(24, "dispatch")["cells"]
    folder = TemporaryDirectory()
    exe = Path(folder.name) / "classify"
    check_output(
        [
            "g++",
            "-O3",
            "-std=c++20",
            Path(__file__).with_name("transition.cpp"),
            "-o",
            exe,
        ]
    )
    assert max(v.bit_length() for r in cells for v in r) <= 256
    masks = " ".join(
        str(v >> (64 * j) & ((1 << 64) - 1))
        for row in zip(*cells)
        for v in row
        for j in range(4)
    )

    def case(a, b, c, H, S, bad):
        P = next(it)
        assert P["case"] == [a, b, list(c)]
        target = P["core"][1][0]
        valid, hits, best, depths = cuts(H, cells, target)
        assert valid == [q[1] for q in P["core"]]
        _, _, full, _ = cuts(H, cells, target, None)
        assert all(t[1] in (1, 8) for i, j, t in full)
        shallow = walker(H, cells, 4)
        control = [
            (s, t)
            for s in valid[0]
            for t in valid[1]
            if shallow([(0, s), (target, t)]) is None
        ]
        assert control
        seed = (
            str(target)
            + " "
            + " ".join(str(t) for r in H for t in r)
            + " "
            + masks
            + " "
        )
        seed += " ".join(f"{i} {j} {9 * k + m}" for i, j, (k, m) in best)
        D = [
            list(map(int, r.split()))
            for r in check_output([exe], input=seed, text=True).splitlines()
        ]
        assert sum(r[3] for r in D) == len(best) * (len(H) - 1)
        w = walker(H, cells)
        for depth, context, g, n, i, j, u, v, z, k in D:
            oldv = H[u][v]
            H[u][v] = z
            assert w([(0, i), (target, j)]) is not None
            H[u][v] = oldv
        return {
            "case": P["case"],
            "core": P["core"],
            "path": hits,
            "depths": depths,
            "control": control,
            "unbounded": [len(full), len({t for i, j, t in full})],
            "cuts": sorted(Counter(t for i, j, t in best).items()),
            "outcomes": D,
        }

    with folder:
        return replay(times, inputs, case)["feasible"]
