"""Independent erasure backups for the two six-mode incidence marks."""

from itertools import combinations
import json
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from .common import get, XXV, HERE
from ..twentysix import fox as f

old = f.old
x = f.x
A = old.A
KEY = f.KEY


def row(a, b, sg):
    return [int(i == a) + sg * int(i == b) for i in range(21)]


def equations(h, k, a, b, sg):
    extra = f.equations(h, k, a)
    extra[-1].extend((i, j, sg * v) for i, j, v in f.equations(h, k, b)[-1])
    return extra


def collision(h, k, a, b, sg, free, seed):
    # A direct contraction at the supplied centre, in integer coordinates.
    assert len(seed) == 18 and len(free) == len(set(free)) == 14
    e = equations(h, k, a, b, sg)
    F, J = old.value(e, seed)
    d, B = x.eliminate(J, free)
    assert [[x.dot(r, [row[j] for row in J]) for j in free] for r in B] == [
        [int(i == j) * d for j in free] for i in free
    ]
    beta = max(abs(x.dot(r, F)) for r in B)
    mass = [sum(abs(v) for i, j, v in q if i in free and j in free) for q in e]
    C = max(x.dot([abs(z) for z in r], mass) for r in B)
    r = 2 + 2 * beta // d
    assert beta + C * r * r < d * r and 2 * C * r < d
    u, w = old.mv(seed, h), old.mv(seed[9:], k)
    v, z = [[A * t for t in s] for s in (seed[3:9], seed[12:])]
    err = r * max(A, *[sum(map(abs, cols)) for m in (h, k) for cols in zip(*m)])
    vals, jac = x.forms(u + v + w + z, f.MONOMIALS)
    assert [x.dot(t, vals) for t in f.BASE] + [vals[a] + sg * vals[b]] == [
        A * y for y in F
    ]
    gap = abs(vals[KEY]) - err * sum(map(abs, jac[KEY])) - 4 * err**2
    assert gap > 0 and min(u + w) > err
    t = max(0, *[(err - m) // (c - err) + 1 for m, c in zip(v + z, w + u)])
    lower = min(
        min(u + w) - err, min(m + t * c for m, c in zip(v + z, w + u)) - (1 + t) * err
    )
    assert lower > 0
    return dict(pair=[a, b, sg], radius=r, shift=t, lower=lower, gap=gap)


def certificate(measure, cones, trees, exe):
    data = [v for r in f.BASE + [measure] + old.grid() + old.inverse() for v in r]
    rays = cones["rays"]
    roots = []
    for i in range(4):
        for j in range(3):
            root = []
            for h, z in enumerate([i, j]):
                t = cones["cycles"][h]
                ids = [t[0], t[z + 1], t[z + 2]]
                root.append(ids)
            roots.append(root)
    assert len(trees) == len(roots) == 12
    data.append(len(roots))
    for root, tree in zip(roots, trees):
        for h, ids in enumerate(root):
            for j in ids:
                u = rays[h][j]
                scale = (1 << 224) // sum(u)
                assert scale > 0
                data.extend(v * scale for v in u)
        data.extend(tree)
    rows = check_output([exe], input=" ".join(map(str, data)), text=True).splitlines()
    out = []
    for k, (root, r) in enumerate(zip(roots, rows, strict=True)):
        region, leaves, depth, least = map(int, r.split())
        assert region == k and least > 0
        out.append(dict(root=root, leaves=leaves, depth=depth, least=least))
    return out


def read(name):
    return [[int(v) for v in r.split()] for r in (HERE / name).read_text().splitlines()]


def run(times, inputs):
    # Revalidate all coordinate failures and the fully marked controls.
    base = get("fox", XXV)
    prior = get("fox")
    t = perf_counter()
    planes = f.replay(base)
    cones = base["cones"]
    faces = f.boundary(planes, cones)
    assert faces == prior["first_zero"]
    assert f.BASE[7] == [-int(i == 19) for i in range(21)]
    assert f.BASE[6] == [-v for v in row(17, 18, 1)]
    for v in prior["collisions"]:
        j = v["index"]
        if j == 19:
            assert (
                v["legacy"] == 7
                and base["real"][0][:2] == [0, 1]
                and v["lower"] == base["real"][0][2]["lower"]
            )
            continue
        w = f.collision(*planes[:2], j, v["free"], v["seed"])
        assert json.loads(json.dumps(w)) == v
    assert sorted(v["index"] for v in prior["collisions"]) == [
        j for j in range(21) if j != KEY
    ]
    times["legacy"] = perf_counter() - t

    t = perf_counter()
    keys = [(*z, s) for z in combinations(range(21), 2) for s in (1, -1)]
    seeds = read("fox_roots.txt")
    lookup = {tuple(r[:3]): r[3:] for r in seeds}
    assert len(lookup) == len(seeds)
    selected = [(8, 12, -1), (10, 12, -1), (12, 13, 1), (13, 20, -1)]
    reduced = []
    failures = []
    for a, b, sg in keys:
        if 19 in [a, b]:
            reduced.append([a, b, sg, a if b == 19 else b])
        elif (a, b, sg) == (17, 18, 1):
            reduced.append([a, b, sg, None])
        elif (a, b, sg) not in selected:
            y = lookup.pop((a, b, sg))
            failures.append(collision(*planes[:2], a, b, sg, y[:14], y[14:]))
    assert not lookup
    e = [int(j == KEY) for j in range(21)]
    assert old.f.f.rank(f.BASE) == 13
    rank = old.f.f.rank(f.BASE + [e] + [row(*v) for v in selected])
    assert rank == 18
    times["seeds"] = perf_counter() - t

    roots = read("fox_cones.txt")
    assert len(roots) == len(selected) * 12
    good = []
    with TemporaryDirectory(prefix="xxvii-math-") as tmp:
        exe = Path(tmp) / "check"
        t = perf_counter()
        check_output(
            [
                "g++",
                "-std=c++17",
                "-O3",
                f.HERE / "cone.cpp",
                "-lgmpxx",
                "-lgmp",
                "-o",
                exe,
            ]
        )
        times["build"] = perf_counter() - t
        for i, k in enumerate(selected):
            t = perf_counter()
            cert = certificate(row(*k), cones, roots[12 * i : 12 * (i + 1)], exe)
            times["cone" + str(i)] = perf_counter() - t
            good.append(
                dict(
                    pair=k,
                    regions=cert,
                    leaves=sum(w["leaves"] for w in cert),
                    depth=max(w["depth"] for w in cert),
                )
            )
        t = perf_counter()
        trees = [
            [int(v) for v in r.split()]
            for r in (f.HERE / "fox_data.txt").read_text().splitlines()[-12:]
        ]
        assert certificate(e, cones, trees, exe) == prior["regions"]
        times["coordinate"] = perf_counter() - t
    return dict(
        order=f.MONOMIALS,
        key=KEY,
        legacy=[len(prior["collisions"]), prior["leaves"]],
        signed=len(keys),
        rank=rank,
        reduced=reduced,
        success=good,
        collisions=failures,
        independent=3,
        disjoint=[k for k in selected if KEY not in k[:2]],
        repeated=2,
    )
