"""Turning actual high-suffix rejections back into a four-row detector."""

from . import coupledrows as c


def optimized(i):
    M = [c.geometry.V[i - d][:4] for d in (60, 16, 1)]
    return [
        (-1) ** k * c.geometry.det([v[:k] + v[k + 1 :] for v in M]) for k in range(4)
    ]


def assess(i, H):
    # Confirm the complete residual sets of the previous fixed menu.
    shifts, *planes = c.native.vectors(i)
    free = set(range(len(H)))
    joint = free.copy()
    V = c.geometry.V[1 : i + 1]
    for h in planes:
        f = tuple(x << (max(shifts) - s) for x, s in zip(h, shifts, strict=True))[::-1]
        z = [c.dot(v[:4], f) for v in V]
        high = sum(map(abs, z))
        bounds = c.support(z)
        for k in tuple(free):
            v = H[k][0]
            a = c.dot(v[:4], f)
            if abs(a) > high:
                free.remove(k)
                joint.discard(k)
            elif not c.keep(a, bounds, *v[4:], 0):
                joint.discard(k)
    F = optimized(i)
    profile = [c.dot(v[:4], F) for v in V]
    radius = sum(map(abs, profile))
    sx = c.support(profile)
    next_free = set()
    next_joint = set()
    for k, (v, _) in enumerate(H):
        a = c.dot(v[:4], F)
        if abs(a) <= radius:
            next_free.add(k)
            if c.keep(a, sx, *v[4:], 0):
                next_joint.add(k)
    assert not ((free - joint) & next_free)
    counts = list(
        map(
            len,
            (
                H,
                free,
                joint,
                next_free,
                next_joint,
                free & next_free,
                joint & next_joint,
            ),
        )
    )
    examples = [H[k][1] for k in sorted(next_free - next_joint)]
    return [i + 15, counts, examples]


SUFFIX = "---++-+-0++-0-"
# Supporting positions proposed using floating LP. Validate afresh over integers.
FACES = [
    (0, [88, 89, 190, 207]),
    (1, [70, 73, 172, 207]),
    (2, [58, 71, 159, 203]),
    (3, [57, 64, 151, 194]),
    (4, [57, 150, 192, 207]),
    (5, [60, 148, 192, 207]),
    (-1, [59, 62, 149, 192, 207]),
]


def witness(i):
    B = list(c.geometry.V[223])
    for j, w in enumerate(SUFFIX[: 222 - i]):
        v = c.geometry.V[222 - j]
        B = [
            x + (1 if w == "+" else -1 if w == "-" else 0) * y
            for x, y in zip(B, v, strict=True)
        ]
    return B


def radial(i, B, delete, J):
    V = c.geometry.V[1 : i + 1]
    det = c.geometry.det
    rows = [j for j in range(6) if j != delete]
    h = [
        (-1) ** k * det([[V[j - 1][a] for a in rows if a != r] for j in J])
        for k, r in enumerate(rows)
    ]

    def dot(v):
        return sum(g * v[j] for g, j in zip(h, rows, strict=True))

    if dot(B) < 0:
        h = [-t for t in h]
    value = dot(B)
    assert value > 0
    S = [dot(v) for v in V]
    support = sum(map(abs, S))
    signs = [0 if j + 1 in J else 1 if t > 0 else -1 for j, t in enumerate(S)]
    assert c.dot(S, signs) == support
    # Solve the remaining columns to meet the supporting ray exactly.
    M = [[V[j - 1][a] for j in J] + [-B[a]] for a in rows]
    rhs = [-sum(v[a] * x for v, x in zip(V, signs, strict=True)) for a in rows]
    d = det(M)
    z = [
        det([r[:j] + [t] + r[j + 1 :] for r, t in zip(M, rhs, strict=True)])
        for j in range(len(rows))
    ]
    if d < 0:
        d = -d
        z = [-t for t in z]
    assert d > 0 and z[-1] > 0 and max(map(abs, z[:-1])) <= d
    assert z[-1] * value == d * support
    for r, y in zip(M, rhs, strict=True):
        assert c.dot(r, z) == d * y
    return [delete, J, d, z]


def stress():
    B = witness(208)
    assert (tuple(B), SUFFIX) in c.geometry.visit(223, 14)
    fits = [radial(208, B, k, J) for k, J in FACES]
    assert all(z[-1] > d for _, _, d, z in fits[:-1])
    assert fits[-1][-1][-1] < fits[-1][-2]
    return [B, fits]


def prefix():
    out = []
    for i, J in ((210, [59, 62, 151, 193, 208]), (209, [59, 62, 149, 192, 207])):
        fit = radial(i, witness(i), -1, J)
        assert (fit[-1][-1] > fit[-2]) == (i == 210)
        out.append(fit)
    assert witness(209) == witness(210)
    return out


def total():
    from itertools import accumulate

    v = witness(208)
    h = optimized(208)
    z = [c.dot(x[:4], h) for x in c.geometry.V[1:209]]
    low = list(accumulate(sorted(z * 2, reverse=True), initial=-sum(z)))[
        208 - sum(v[4:])
    ]
    hit = -c.dot(v[:4], h)
    assert low < hit <= sum(map(abs, z))
    return [low, hit]


def run(times, inputs):
    result = [assess(m - 15, c.geometry.visit(m, 14)) for m in range(220, 225)]
    return {"fronts": result, "stress": stress(), "prefix": prefix(), "total": total()}
