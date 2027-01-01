"""Last contacts of the terminal dates and one renewal of a seller failure set."""

import json
from argparse import ArgumentParser
from itertools import combinations, product
from pathlib import Path

import numpy as np

from ..fiftyfour._borrow import Routes
from ..fiftyseven.movement import read
from ..fiftysix.firstvacancy import supplies
from ..fiftysix.latepacking import INDEPENDENT
from ..fiftythree.owners import sources
from ..sixty import movement_return as origin

CUTS = [{45, 166}, {45, 147}, {78, 147}, {78, 84, 211}, {0, 211}, {0, 157, 184}]
LEFT = [166, 45, 147, 78, 211, 0]
RIGHT = [45, 147, 78, 211, 0, 157]
FORK = [{32, 157, 170}, {157, 191}]


def closure(sets, start, drop):
    out = set(start)
    while True:
        more = out.union(*(v for v in sets if v not in drop and out & v))
        if more == out:
            return out
        out = more


def ledger(base, end, b, m, x):
    # slack is pessimistically charged at its greatest possible effect.
    u = int(b == 1 and m == 2 and x)
    rows = [
        2 if m == 2 else 0,  # extra displacement
        b - 1,  # second late double J
        2 * b,  # repaying the exclusive owners of the doubles before returning them
        (2 * m if b == 1 else 2) if end == 170 else 0,
        x,  # 208
        5 - u,  # returns after reserving the 166 debit
        1,  # an exit via the fork
        1,  # date 60
        4 - u - (1 - x),  # intermediate occupations
        4,  # four further singleton payments
        -3 * (b - 1),  # sole global exception
    ]
    return [b, m, x, rows, base + sum(rows)]


def owner(k, service):
    P, _, R = supplies(service)
    masks = P + R
    I = set(INDEPENDENT)
    assert len(P) == 83 and len(I) == 83 and not {22, 208} & I
    assert [x for x in masks if len(x & I) > 1] == [P[2], P[36]]
    assert all(masks.count(m) == 1 for m in CUTS + FORK)
    assert P[54] == {45, 106, 172}
    for x, y in [
        (106, 54),
        (172, 54),
        (84, 75),
        (184, 32),
        (144, 61),
        (87, 79),
        (112, 80),
    ]:
        assert [z for z in masks if x in z] == [P[y], {x}]
    for x, y in [(157, 32), (211, 75), (172, 54), (144, 61)]:
        assert [m for m in masks if m & I and x in m] == [P[y]]
    assert {106, 84, 184, 147, 185} <= I and 172 not in I
    assert [m for m in masks if 147 in m] == [P[53], {147}, {78, 147}]
    assert P[60] & P[61] & I == {185}
    assert all(not m & I for m in FORK)
    assert max(len(set(m) & {157, 211, 172, 144}) for m in masks) <= 1
    assert P[19] == {114, 208} and {62, 114, 208} in R
    assert all(masks.count(P[i]) == 1 for i in [32, 53, 54, 75])
    for i in [32, 53, 54, 75]:
        assert (
            service.H[service.P[i]] not in service.unused
            or not service.unused[service.H[service.P[i]]]
        )
    start = P[2] | P[36]
    proofs = []
    previous = set()
    for j, group in enumerate([*[[x] for x in CUTS], FORK]):
        block = closure(masks, start, group)
        if j == 3:
            block.add(84)
        if j == 5:
            block.add(184)
        assert previous < block and not block & set.union(*P[79:])
        assert [v for v in masks if v & block and v - block] in [group, group[::-1]]
        if j < 6:
            assert LEFT[j] in block and CUTS[j] - block == {RIGHT[j]}
        else:
            assert 157 in block
        previous = block
        proofs.append(sorted(block))
    base = origin.owner(k, service)
    cases = []
    for (path, edited, _, prices, chosen), old in zip(
        read("firstvacancy")[k]["rows"], base["costs"], strict=True
    ):
        assert path[-1] == old[0] and prices[-1] == old[1]
        assert {32, 53, 54, 75} <= set(edited) and 60 not in edited
        assert [x for x in path if x in LEFT + RIGHT] == [166, 45, 147, 78, 211, 0, 157]
        C = set(chosen[-1])
        assert {84, 184, 106, 172} <= C and not C & {45, 78, 147}
        assert not C & {32, 157, 170}
        if 191 in C:
            assert path[-1] == 214 and 191 in path
        cases.append(
            [
                path[-1],
                prices[-1],
                [
                    ledger(prices[-1], path[-1], b, m, x)
                    for b, m, x in [(1, 1, 1), (1, 2, 1), (1, 2, 0), (2, 2, 1)]
                ],
            ]
        )
    return {"sides": proofs, "cases": cases}


SETS = [S for h in range(3) for S in combinations(range(16), h) if S != (14, 15)]
PAIR = np.array(list(combinations(range(16), 2)))
MEMBER = np.array([[j in S for j in range(16)] for S in SETS])


def prices():
    D = origin.sellers()["D"]

    def price(i, j, k):
        start = D[k if k <= i else 0]
        return D[i] - start + max(D[-1] - D[j], D[j - 1] - start if j > i + 1 else 0)

    menus = np.array(
        [
            [
                [
                    min(price(i, j, k) for j in range(i, 16) if j not in S)
                    for k in range(16)
                ]
                for i in range(15)
            ]
            for S in SETS
        ],
        dtype=np.int16,
    )
    return menus


def joined(mode):
    dm = MEMBER[:, None, :] & ~MEMBER[None, :, :]
    costs = dm.sum(axis=2)
    if mode == "fixed":
        return costs + costs.T == 0
    if mode == "flip":
        return costs + costs.T <= 1
    if mode == "move":
        return (costs == costs.T) & (costs <= 1)
    if mode == "reset":
        return costs >= 0
    raise ValueError(mode)


def policy(matrix, slots):
    active = matrix[slots]
    # Arrays have one row per initial set and one column per checkpoint.
    full = int(active.min(axis=1).max())
    single = active.max(axis=0)
    combined = np.minimum(active[:, PAIR[:, 0]], active[:, PAIR[:, 1]]).max(axis=0)
    pair = PAIR[combined.argmin()]
    left = active[:, None, :]
    tests = MEMBER[slots, :, None]
    ends = np.stack([np.where(test, left, -1).max(axis=0) for test in (~tests, tests)])
    scores = ends.min(axis=2).max(axis=0)
    name = int(scores.argmin())
    pairs = []
    if slots.all() and full < scores[name]:
        # A sender reading only two seller statuses. Force each observation
        # cell to share one checkpoint, then test a menu of size two.
        safe = active <= full
        for a, b in PAIR:
            code = MEMBER[:, a].astype(int) + 2 * MEMBER[:, b]
            valid = np.array([safe[code == v].all(axis=0) for v in range(4)])
            feasible = (valid[:, PAIR[:, 0]] | valid[:, PAIR[:, 1]]).all(axis=0)
            if np.any(feasible):
                i, j = PAIR[np.flatnonzero(feasible)[0]]
                result = np.where(valid[:, i], i, j)
                pairs.append([[int(a), int(b)], result.tolist()])
        assert len(pairs) == 2
    return [
        full,
        int(single.min()),
        int(combined.min()),
        pair.tolist(),
        int(scores[name]),
        name,
        scores.tolist(),
        ends[:, name, :].argmin(axis=1).tolist(),
        pairs,
    ]


def renew(menu, mode, start=None, end=None):
    keep = np.ones(len(SETS), bool)
    network = joined(mode)
    if start is not None:
        keep = ~MEMBER[:, start]
    if end is not None:
        network &= ~MEMBER[None, :, end]
    assert np.all(network[keep].any(axis=1))
    post = np.where(network[:, :, None, None], menu[None, :, :, :], -1).max(axis=1)
    backwards = np.maximum.accumulate(post[:, ::-1, :], axis=1)[:, ::-1, :]
    ahead = np.maximum.accumulate(menu, axis=1)
    cases = []
    for i in range(16):
        M = np.maximum(
            ahead[:, i - 1, :] if i else 0, backwards[:, i, :] if i < 15 else 0
        )
        row = policy(M, keep)
        if not cases or row != cases[-1][1]:
            cases.append([i, row])
    return cases


def sellers():
    menu = prices()
    modes = ["fixed", "flip", "move", "reset"]
    result = {m: renew(menu, m) for m in modes}
    result["split"] = [
        [i, j, m, renew(menu, m, i, j)]
        for i, j in product((14, 15), repeat=2)
        for m in modes[1:]
    ]
    return result


def run():
    p, t = sources()
    return {
        "owner": [owner(k, Routes(p, x)) for k, x in enumerate(t)],
        "sellers": sellers(),
    }


if __name__ == "__main__":
    parser = ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
