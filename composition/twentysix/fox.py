"""Positive Fox products with two incidence marks and one extra reading."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from .common import get
from ..twentyfive import fox as old

x = old.x
D, A = old.D, old.A
MONOMIALS, BASE, *_ = x.panel()
KEY = MONOMIALS.index((3, 5))
HERE = Path(__file__).parent


def equations(h, k, index):
    # The physical coefficient includes both orders for off-diagonal terms.
    m, n = MONOMIALS[index]
    row = []
    for d, plane, sg in [(0, h, 1), (9, k, -1)]:
        for i, col in enumerate(plane):
            for a, b in sorted({(m, n), (n, m)}):
                row.append((i + d, 2 + b + d, sg * col[a - 1]))
    return old.system(h, k) + [row]


def collision(h, k, index, free, seed):
    missing = -1 - index
    if missing >= 0:
        # Force the first entry of one marked vector to vanish using
        # a nonzero first entry in the opposite partner.
        e = old.system(h, k) + [
            [
                (9 * missing + i, 3 + 9 * (1 - missing), v[0])
                for i, v in enumerate((h, k)[missing])
            ]
        ]
    else:
        e = equations(h, k, index)
    assert len(seed) == 18 and len(set(free)) == len(free) == 14
    u = [z * (D // 10**13) for z in seed]
    for _ in range(4):
        F, J = old.value(e, u)
        den, adj = x.eliminate(J, free)
        for j, r in zip(free, adj):
            u[j] -= (x.dot(r, F) + den // 2) // den
    F, J = old.value(e, u)
    den, adj = x.eliminate(J, free)
    assert [[x.dot(r, [row[j] for row in J]) for j in free] for r in adj] == [
        [int(i == j) * den for j in free] for i in free
    ]
    beta = max(abs(x.dot(a, F)) for a in adj)
    mass = [sum(abs(t) for i, j, t in row if i in free and j in free) for row in e]
    C = max(x.dot([abs(z) for z in row], mass) for row in adj)
    radius = 2 + 2 * beta // den
    assert beta + C * radius**2 < den * radius and 2 * C * radius < den
    a, b = old.mv(u, h), old.mv(u[9:], k)
    v, z = [[A * t for t in row] for row in [u[3:9], u[12:]]]
    err = radius * max(
        A,
        *[sum(map(abs, col)) for col in zip(*h)],
        *[sum(map(abs, col)) for col in zip(*k)],
    )
    vals, jac = x.forms(a + v + b + z, MONOMIALS)
    extra = vals[index] if missing < 0 else (a, b)[missing][0] * (z, v)[missing][0]
    assert [x.dot(w, vals) for w in BASE] + [extra] == [A * s for s in F]
    # The separation always occurs in the successful new coordinate itself.
    gap = abs(vals[KEY]) - err * sum(map(abs, jac[KEY])) - 4 * err**2
    marked = a + b
    pairs = list(zip(v + z, b + a))
    if missing >= 0:
        omit = 6 * missing
        assert abs(marked.pop(omit)) <= err
        val, _ = pairs.pop(6 - omit)
        assert val > err
    assert gap > 0 and min(marked) > err
    t = max(0, *[(err - d) // (c - err) + 1 for d, c in pairs])
    lower = min(min(marked) - err, min(d + t * c for d, c in pairs) - (1 + t) * err)
    if missing >= 0:
        lower = min(lower, val - err)
    assert lower > 0
    return dict(
        monomial=MONOMIALS[index] if missing < 0 else None,
        index=index,
        free=free,
        seed=seed,
        centre=u,
        radius=radius,
        err=err,
        shift=t,
        lower=lower,
        gap=gap,
        scale=A * D,
    )


def replay(p):
    planes = [v["plane"] for v in p["planes"]]
    for v in p["planes"]:
        prime = v["witness"]["p"]
        cert = old.f.full_plane(v["plane"], prime)
        assert cert["rank"] == 8 and dict(p=prime, **cert) == v["witness"]
    for i, j, w in p["real"]:
        assert old.f.f.rank(planes[i] + planes[j]) == 6
        assert old.real(planes[i], planes[j], w["free"], w["seed"]) == w
    assert old.cones(planes, iter(r[2] for r in p["cones"]["faces"])) == p["cones"]
    return planes


def supports(rays):
    found = {}
    for m in range(1, 1 << len(rays)):
        rows = [v for i, v in enumerate(rays) if m >> i & 1]
        support = sum(1 << j for j, col in enumerate(zip(*rows)) if any(col))
        found.setdefault(support, []).append(m)
    return [[s, len(v)] for s, v in sorted(found.items())]


def certify(cones, trees, times):
    rays, cycles = cones["rays"], cones["cycles"]
    # Independent positive rescalings preserve the closed cones exactly.
    data = [
        v
        for row in BASE
        + [[int(j == KEY) for j in range(21)]]
        + old.grid()
        + old.inverse()
        for v in row
    ]
    data.append(12)
    roots = []
    for i in [0, 1]:
        assert [j for j, v in enumerate(rays[i]) if v[0] == 0] == cycles[i][:2]
        assert all(rays[i][j][1] > 0 for j in cycles[i][:2])
    for i in range(4):
        for j in range(3):
            root = []
            for h, tri in enumerate((i, j)):
                loop = cycles[h]
                ids = [loop[0], loop[tri + 1], loop[tri + 2]]
                root.append(ids)
                for k in ids:
                    v = rays[h][k]
                    scale = (1 << 224) // sum(v)
                    assert scale > 0
                    data.extend(x * scale for x in v)
            data.extend(next(trees))
            roots.append(root)
    assert next(trees, None) is None
    with TemporaryDirectory() as d:
        path = Path(d) / "cone"
        t = perf_counter()
        check_output(
            [
                "g++",
                "-std=c++17",
                "-O3",
                HERE / "cone.cpp",
                "-lgmpxx",
                "-lgmp",
                "-o",
                path,
            ]
        )
        times["build"] = perf_counter() - t
        t = perf_counter()
        rows = check_output(
            [path], input=" ".join(map(str, data)), text=True
        ).splitlines()
        times["positive"] = perf_counter() - t
    out = []
    for h, (root, row) in enumerate(zip(roots, rows, strict=True)):
        region, leaves, depth, least = map(int, row.split())
        assert region == h and least > 0
        out.append(dict(root=root, leaves=leaves, depth=depth, least=least))
    return out


def boundary(planes, cones):
    data = [
        list(map(int, r.split()))
        for r in (HERE / "fox_edges.txt").read_text().splitlines()
    ]
    assert len(data) == 4 and len(data[-1]) == 78
    witnesses = [collision(*planes[:2], -1 - r[0], r[1:15], r[15:]) for r in data[:-1]]
    assert sorted(w["index"] for w in witnesses) == [-2, -2, -1]
    sides = []
    for rays in cones["rays"][:2]:
        selected = [v for v in rays if not v[0]]
        assert len(selected) == 2
        sides.append(selected)
    grid = [[i, 5 - i] for i in range(6)]
    M = [[v[0] ** a[0] * v[1] ** a[1] for a in grid] for v in grid]
    d, B = x.eliminate(M, list(range(6)))
    assert old.comb(B, M) == [[d * int(i == j) for j in range(6)] for i in range(6)]
    values = [
        [x.dot(data[-1], old.minors(u, w)) for w in old.comb(grid, sides[1])]
        for u in old.comb(grid, sides[0])
    ]
    coeff = old.comb(B, list(zip(*old.comb(B, values))))
    assert min(map(min, coeff)) > 0
    return dict(
        first_nonzero_cost=[[1, 1], [1, 0]], witnesses=witnesses, coefficients=coeff
    )


def run(times, inputs):
    p = get("fox")
    t = perf_counter()
    planes = replay(p)
    times["legacy"] = perf_counter() - t
    records = iter(
        [
            list(map(int, r.split()))
            for r in (HERE / "fox_data.txt").read_text().splitlines()
        ]
    )
    t = perf_counter()
    fails = []
    for j in range(21):
        if j == KEY:
            continue
        if j == 19:
            assert [int(i == j) for i in range(21)] == [-z for z in BASE[7]]
            assert p["real"][0][:2] == [0, 1] and p["real"][0][2]["lower"] > 0
            fails.append(
                dict(
                    monomial=MONOMIALS[j],
                    index=j,
                    legacy=7,
                    lower=p["real"][0][2]["lower"],
                )
            )
        else:
            row = next(records)
            assert row[0] == j and len(row) == 33
            fails.append(collision(*planes[:2], j, row[1:15], row[15:]))
    times["positive_collisions"] = perf_counter() - t
    regions = certify(p["cones"], records, times)
    t = perf_counter()
    faces = boundary(planes, p["cones"])
    times["first_nonzero"] = perf_counter() - t
    return dict(
        planes=[r["point"][0] for r in p["planes"]],
        self_primes=[r["witness"]["p"] for r in p["planes"]],
        old_real=[w["gap"] for i, j, w in p["real"]],
        opposite=[r[-2] for r in p["cones"]["faces"]],
        supports=[supports(r) for r in p["cones"]["rays"]],
        price=1,
        extra=MONOMIALS[KEY],
        regions=regions,
        first_zero=faces,
        leaves=sum(r["leaves"] for r in regions),
        collisions=fails,
    )
