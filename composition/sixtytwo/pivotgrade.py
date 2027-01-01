"""A grade ticket paid one date late on the actual 49-product bank."""

from functools import cache
from itertools import combinations

import numpy as np

from ..sixtyone.spinorgames import bank, histories, past
from ._write import emit


def tree(available, cap):
    @cache
    def search(pop, remaining, seen, visited):
        if pop.bit_count() == 1 and seen:
            return pop.bit_length() - 1
        if not remaining or pop.bit_count() > 2**remaining - int(not seen):
            return None
        tries = []
        for i, j, z in available:
            offset = 1 << (2 * i)
            b = visited | offset
            if visited & offset:
                b |= 2 * offset
            if b.bit_count() > cap:
                continue
            u, v = pop & ~z, pop & z
            if not v or (not u and seen):
                continue
            tries.append((max(u.bit_count(), v.bit_count()), i, j, u, v, b))
        for _, i, j, u, v, b in sorted(tries):
            left = search(u, remaining - 1, seen, b) if u else -1
            if left is None:
                continue
            right = search(v, remaining - 1, True, b)
            if right is not None:
                return [i, j, left, right]
        return None

    return search((1 << 21) - 1, 5, False, 0)


def run():
    _labels, M, frames = histories()
    old = past(61, "spinormarked")
    abc = bank("recursive")
    prices = []
    values = {}
    menus = {}
    for i in old["allowed"]:
        r = frames[i][0]
        a, b, c = [p[:, r, :][:, :, r].reshape(392, 64) for p in abc]
        x = M.reshape(21, 64) @ a.T
        y = M.transpose(0, 2, 1).reshape(21, 64) @ b.T
        raw = x * y
        assert np.array_equal(
            raw @ c, np.tile(np.eye(8, dtype=int).reshape(1, 64), (21, 1))
        )
        prices.append([i, *[int(abs(u).max()) for u in (a, b, c, x, y, raw)]])
        values[i] = raw
        menu = {}
        for j, col in enumerate(raw.T):
            assert len(set(abs(col)) - {0}) <= 1
            mask = sum(1 << int(k) for k in np.flatnonzero(col))
            if mask:
                menu.setdefault(mask, j)
        menus[i] = [(i, j, v) for v, j in menu.items()]
    checks = []
    for d in (-1, 1):
        for g in (-1, 1):
            for h in range(21):
                node = old["adaptive"]
                order = []
                while isinstance(node, list):
                    i, opts, data = node
                    j, sign = opts[0]
                    raw = d * g * int(values[i][h, j])
                    node = dict(data)[raw * sign]
                    order.append(i)
                assert node == h + 21 * (d * g < 0)
                checks.append([d, g, h, order])
    hits = []
    worst = 0
    limits = []
    for i in old["allowed"][1:]:
        assert (
            len({tuple(abs(values[b][k]).tobytes() for b in (0, i)) for k in range(21)})
            < 21
        )
    for a, b in combinations(old["allowed"][1:], 2):
        G = (0, a, b)
        if len({tuple(abs(values[i][k]).tobytes() for i in G) for k in range(21)}) < 21:
            continue
        offer = [q for i in G for q in menus[i]]
        for k in (3, 4):
            obs = tree(offer, k)
            if obs is not None:
                break
        limits.append([a, b, k if obs else None])
        if obs is None:
            continue
        k_limit = k
        tapes = []
        for k in range(21):
            t = obs
            visits = []
            while isinstance(t, list):
                i, j, p, q = t
                z = int(values[i][k, j])
                visits.append([i, j, z])
                t = q if z else p
            assert (
                k == t
                and any(x for _, _, x in visits)
                and sum(min(2, sum(r == i for r, j, z in visits)) for i in G) <= k_limit
            )
            worst = max(worst, len(visits))
            tapes.append(visits)
        hits.append([k_limit, a, b, obs, tapes])
    hits.sort()
    return {
        "heights": prices,
        "constant": checks,
        "available": limits,
        "timed": hits[:1],
        "depth": worst,
    }


if __name__ == "__main__":
    emit(run)
