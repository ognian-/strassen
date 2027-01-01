"""LXI. Actual unit planes, separated angular laws and allowed frame changes."""

import itertools as it
from collections import Counter
from fractions import Fraction as Q
from math import isqrt

import numpy as np

from composition.sixty.lieorders import ORDERS, Order, cd

from ._write import emit
from .diagonal import mass


def frame_list(o):
    """Matrices doubled in Euclidean coordinates, first three axes permuted up to sign."""
    rows = o.units @ o.U.T
    units = rows[~rows[:, :4].any(axis=1)]
    mult = cd(8)
    eye = np.eye(8, dtype=int)
    accepted = []
    for p in it.permutations([1, 2, 3]):
        for a, b in it.product([1, -1], repeat=2):
            v = eye[p[0]] * a
            w = eye[p[1]] * b
            z = np.einsum("i,j,ijk->k", v, w, mult)
            g = np.array([eye[0], v, w, z])
            for u in units:
                right = np.einsum("ai,j,ijk->ak", g, u, mult)
                m = np.vstack([2 * g, right])
                if ((o.V @ m.T @ o.U) % 4).any():
                    continue
                accepted.append(("".join(map(str, p)), m))
    stack = np.array([m for p, m in accepted])
    assert np.all(stack @ stack.transpose(0, 2, 1) == 4 * eye)
    # Check every product on basis vectors independently.
    assert np.array_equal(
        np.einsum("air,ajs,rsk->aijk", stack, stack, mult, optimize=True),
        2 * np.einsum("ijr,ark->aijk", mult, stack),
    )
    return accepted


def frames(o):
    accepted = frame_list(o)
    by_kind = {}
    for name, pairs in [
        ("all", accepted),
        ("axes", [(p, m) for p, m in accepted if max(m[4] ** 2) == 4]),
    ]:
        by_kind[name] = dict(Counter(p for p, m in pairs))
    if o.name == "octaves":
        by_kind["moving_example"] = next(m.tolist() for p, m in accepted if p == "231")
    return by_kind


def labels(o):
    """Enumerate pairs of unoriented unit rays. A hexagon has three of these."""
    units = o.units
    chosen = units[units[np.arange(len(units)), (units != 0).argmax(axis=1)] > 0]
    lookup = {tuple(sign * x): idx for idx, x in enumerate(chosen) for sign in [1, -1]}
    grams = chosen @ o.G @ chosen.T
    pair_idx = np.full_like(grams, -1)
    pairs = []
    for i, j in it.combinations(range(len(chosen)), 2):
        if pair_idx[i, j] >= 0:
            continue
        d = int(grams[i, j])
        a, b = chosen[i], chosen[j] * (d or 1)
        assert abs(d) <= 1
        sites = (i, j, lookup[tuple(a - b)]) if d else (i, j)
        for u, v in it.combinations(sites, 2):
            assert pair_idx[u, v] < 0
            pair_idx[u, v] = pair_idx[v, u] = len(pairs)
        pairs.append((i, j, int(bool(d)), a, b))
    assert len(pairs) == o.squares + o.hexagons
    # Unit translations act on planes, possibly moving the identity.
    I, J = np.array([(i, j) for i, j, *_ in pairs]).T
    actions = np.concatenate([o.L(chosen), o.R(chosen)])
    moved = chosen @ actions.transpose(0, 2, 1)
    tr = np.array([[lookup[tuple(x)] for x in line] for line in moved])
    maps = pair_idx[tr[:, I], tr[:, J]]
    assert np.all(np.sort(maps, axis=1) == np.arange(len(pairs)))
    unseen = set(range(len(pairs)))
    orbits = {0: [], 1: []}
    while unseen:
        root = min(unseen)
        d = pairs[root][2]
        group = {root}
        while True:
            nxt = group.union(map(int, maps[:, list(group)].ravel()))
            if group == nxt:
                break
            group = nxt
        assert group <= unseen and all(pairs[k][2] == d for k in group)
        orbits[d].append(len(group))
        unseen -= group
    data = {}
    for d, kind in enumerate(("square", "hex")):
        bases = np.array([(a, b) for i, j, q, a, b in pairs if q == d]).reshape(
            -1, 2, o.n
        )
        count = 0
        if len(bases):
            rays = bases @ o.G @ o.e
            q = rays[:, 0] ** 2 + rays[:, 1] ** 2 - d * rays[:, 0] * rays[:, 1]
            count = int(sum(q == 4 - d))
        data[kind] = {
            "count": len(bases),
            "with_identity": count,
            "orbits": sorted(orbits[d]),
        }
        data[d] = bases
    return data


def model(d, p):
    # dot= d/2, z= a+b exp(i*theta). Enumerate the actual plane points.
    r = isqrt(2 * p)
    pts = np.array(
        [
            (a, b)
            for a, b in it.product(range(-r, r + 1), repeat=2)
            if a * a + d * a * b + b * b == p
        ]
    )
    assert len(pts) == 8 + 4 * d
    T = np.array([2 * a + d * b for a, b in pts], dtype=object)
    x, y = T * 0 + 2, T
    moments = {}
    for h in range(1, 13):
        moments[h] = Q(int(sum(y)), 2 * len(pts) * p ** (h // 2))
        if h % (4 + 2 * d):
            assert not moments[h]
        x, y = y, T * y - p * x
    return pts, moments


def run():
    data = {}
    for name in ORDERS:
        o = Order(name)
        d = labels(o)
        out = data[name] = {k: d[k] for k in ("square", "hex")}
        if o.n == 8:
            out["frames"] = frames(o)
        for p in (13, 37):
            shells = []
            for shape in (0, 1):
                pts, _m = model(shape, p)
                vectors = (pts @ d[shape]).reshape(-1, o.n)
                assert np.all(o.N(vectors) == p)
                shells.append(vectors)
            shell = np.concatenate(shells)
            assert len(np.unique(shell, axis=0)) == len(shell)
            result = out[str(p)] = {"vectors": len(shell)}
            both = [model(i, p)[1] for i in (0, 1)]
            for key, nums in (
                ("planes", [len(d[i]) for i in range(2)]),
                ("incidences", list(map(len, shells))),
            ):
                increments = {
                    h: mass(h)
                    * sum(num * m[h] for num, m in zip(nums, both, strict=True))
                    / sum(nums)
                    for h in range(1, 13)
                }
                share = increments[4] / (mass(4) * both[0][4])
                assert share == Q(nums[0], sum(nums))
                assert (1 - share) * both[1][6] * mass(6) == increments[6]
                result[key] = {
                    "decoded": str(share),
                    "increments": {h: str(v) for h, v in increments.items() if v},
                }
    return data


if __name__ == "__main__":
    emit(run)
