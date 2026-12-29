"""Parity populations paying for a prescribed annular reading and the order-21 defect."""

from math import gcd

import numpy as np

from ..fiftyfive._ulamsites import rings
from ..fiftyfive.oddmotion import arrange
from ..fiftyfive.ulamodd import offset_map
from ..fiftysix._oriented import board, ideal, rotate, shortcut
from ..fiftysix.lagjoint import pair, readings
from ..fortyseven.common import past
from ._records import certify, search

UNITS = (1, 2, 4, 5, 8, 10)
BANDS = (4096, 5120, 7168, 8192)


def abstract():
    _masks, W, orbit, _, pairs = board(7)
    A = W[pairs[:, 0]]
    r = past(56, "radiallag")["14"]
    v = np.array(r["mixed"]["2/8"]["witness"])
    _, C, L = readings(7)
    _, old = pair(C, L, 2, 8, 15)
    b, z = pair(C, L, 1, 2, 11)
    y = z[b.index([4, 10])]
    slopes = {j: np.array(h) for j, _, _, h in r["rows"]}
    assert not np.any(old @ v % 21) and gcd(int(y @ v), 21) == 1
    assert slopes[38][-1] == 1 and gcd(int(slopes[35] @ v), 21) == 1
    for p, q in pairs:
        assert np.array_equal(W[p], -W[q])
        if np.any(W[p]):
            assert (orbit == p).sum() == (orbit == q).sum() == 14
    profiles = []
    for s in range(7):
        present = set(orbit[ideal(14, s, True)])
        missing = [
            i for i, (p, q) in enumerate(pairs) if p not in present or q not in present
        ]
        bad = next((i for i in missing if int(A[i] @ v) % 21), None)
        assert bad is not None
        profiles.append([s, *map(int, pairs[bad]), int(A[bad] @ v) % 21])
    return A, v, old, y, slopes, profiles


def movement(u):
    masks, W, _, _, _ = board(7)
    values = W @ u
    offsets = offset_map(7)
    plans = []
    for x in masks:
        if values[x]:
            T = tuple(i for i in range(14) if x >> i & 1)
            p, s, w = arrange(T)
            plans.append([len(w), int(x), int(values[x]), p, s, w])

    def first(test):
        a, b, v, p, s, w = min(q for q in plans if test(q[2]))
        reading = sum(
            int(values[x]) * offsets[tuple(i for i, j in enumerate(p) if x >> j & 1)]
            for x in masks
        )
        assert reading == 4096 * v
        union = sum(int(values[x]) for x in masks if x & ~b)
        signed = sum(
            int(values[x]) * (-1) ** (7 - int(x & b).bit_count()) for x in masks
        )
        assert union == -v and signed == 128 * v
        return [a, b, v, (s + 7) % 14, w, reading, union, signed]

    return [first(lambda v: True), first(lambda v: gcd(21, v) == 1)]


def counts(a, c):
    _, W, orbit, reps, pairs = board(7)
    n = len(W)
    keys = (7, 8)
    hist = {s: np.zeros(n, dtype=np.int64) for s in keys}
    for r, h in rings(a, a + 255, 7):
        y = np.arange(8 * r) + (2 * r - 1) ** 2 + c
        for _ in range((h & -h).bit_length() - 1 + 7):
            y = shortcut(y)
        for s in keys:
            z = (1 << np.arange(14)) @ (y.reshape(14, h) & 1)
            hist[s] += np.bincount(orbit[z], minlength=n)
            y = shortcut(y)
    fixed = abs(W[reps] @ r0())
    return {
        s: (hist[s][pairs].min(axis=1), int((hist[s][reps] - fixed).min()))
        for s in keys
    }


def labels(a, c, s, need):
    _, W, orbit, _, pairs = board(7)
    left = np.zeros(len(W), dtype=int)
    left[pairs[:, 0]] = left[pairs[:, 1]] = need
    chosen = []
    for r, h in rings(a, a + 255, 7):
        q = (h & -h).bit_length() - 1
        y = np.arange(8 * r) + (2 * r - 1) ** 2 + c
        for _ in range(q + s):
            y = shortcut(y)
        z = (1 << np.arange(14)) @ (y.reshape(14, h) & 1)
        for j in np.flatnonzero(left[orbit[z]]):
            x = int(z[j])
            p = orbit[x]
            if left[p]:
                left[p] -= 1
                chosen.append([r, int(j + 1), x])
    assert not left.any() and len(chosen) == 2 * int(need.sum())
    return chosen


def check_labels(a, c, s, chosen, need):
    _, W, _orbit, _, pairs = board(7)
    assert len({(r, t) for r, t, _ in chosen}) == len(chosen)
    H = np.zeros(len(W), dtype=int)
    for r, t, x in chosen:
        h = 4 * r // 7
        assert r % 7 == 0 and a <= r < a + 256 and 1 <= t <= h
        q = (h & -h).bit_length() - 1
        word = 0
        for i in range(14):
            z = (2 * r - 1) ** 2 + c + t - 1 + i * h
            for _ in range(q + s):
                z = (3 * z + 1) // 2 if z % 2 else z // 2
            word |= (z % 2) << i
        assert word == x
        for i in range(14):
            H[rotate(x, 14, i)] += 1
    assert np.array_equal(H[pairs[:, 0]], need) and np.array_equal(H[pairs[:, 1]], need)


def probe(A, v, k, ceiling, supply=None):
    rows, proof = search(A, v * k, 21, ceiling, supply)
    exact, stats = certify(A, v * k, 21, ceiling, proof, supply)
    assert sorted(rows) == sorted(exact)
    return rows, proof, stats


def run(times, inputs):
    A, v, old, y, slopes, ideal_tests = abstract()
    answer = {"before_seven": ideal_tests, "lifts": []}
    all_rows = []
    for k in UNITS:
        reps, proof, tally = probe(A, v, k, 680)
        answer["lifts"].append([k, tally, proof])
        for z in reps:
            assert not np.any(old @ z % 21)
            all_rows.append([int(abs(A @ z).sum()), k, z])
    answer["diagrams"] = []
    for mass, k, z in sorted(all_rows):
        answer["diagrams"].append(
            {
                "side": mass,
                "class": k,
                "lift": z,
                "motion": movement(z),
                "peak": int(abs(A @ z).max()),
                "lag": int(y @ z),
                "slopes": [int(slopes[j] @ z) for j in (35, 38)],
            }
        )
    _, k, z = min(all_rows)
    needs = abs(A @ z)
    joint = np.maximum(needs, abs(A[:, -1]))
    answer["costs"] = [
        int(needs.sum()),
        int(joint.sum()),
        int((joint + (joint > 0)).sum()),
    ]
    answer["supply"] = {}
    for a in BANDS:
        for c in (1, 2):
            for s, (p, prior) in counts(a, c).items():
                price = [
                    int((p - needs).min()),
                    int((p - joint).min()),
                    int((p - joint - (joint > 0)).min()),
                ]
                key = f"{a}/{c}/{s}"
                fixed = abs(A @ r0()) if a < 7000 else None
                if fixed is not None:
                    known = past(56, "radiallag")["14"]["mod21"]["spare"][key]
                    assert prior == known and prior <= int((p - fixed).min()), (
                        key,
                        prior,
                        known,
                        int((p - fixed).min()),
                    )
                record = {
                    "availability": p.tolist(),
                    "margin": price,
                    "previous_all_orbits": prior,
                }
                answer["supply"][key] = record
                if price[0] < 0:
                    missing = []
                    for t in UNITS:
                        tiny = abs((A @ (v * t) + 10) % 21 - 10)
                        bad = np.flatnonzero(p < tiny)
                        missing.append(
                            [t, int(bad[0]), int(tiny[bad[0]])] if len(bad) else [t]
                        )
                    record["exclusions"] = missing
                if a >= 7000 and price[2] >= 0:
                    buy = joint + (joint > 0)
                    chosen = labels(a, c, s, buy)
                    check_labels(a, c, s, chosen, buy)
                    record["bank"] = chosen
    return answer


def r0():
    return np.array(past(56, "radiallag")["14"]["mod21"]["u"])
