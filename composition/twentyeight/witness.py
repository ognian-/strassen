"""One-shot and phased messages with a delayed physical coefficient."""

import json
from collections import Counter
from functools import cache
from itertools import product
from math import gcd
from time import perf_counter

from ..twentyseven import witness as prior
from .common import get


def unique(rows, k):
    return len({r[k] for r in rows}) <= 1


def bits(n):
    return (n - 1).bit_length()


def restrict(rows, key):
    out = {}
    for v in rows:
        out.setdefault(key(v), []).append(v)
    return list(map(tuple, out.values()))


def canon(rows):
    a = {}
    b = {}
    return tuple(
        sorted(
            {
                (q, a.setdefault(u, len(a)), b.setdefault(v, len(b)), w)
                for q, u, v, w in rows
            }
        )
    )


@cache
def game(rows, early=3):
    # A raw message reads one of the three named bits. An answer index is
    # allowed to depend on the current public equivalence class.
    @cache
    def adaptive(S, phase):
        if phase == 0 and unique(S, 1):
            return max(adaptive(c, 1) for c in restrict(S, lambda r: r[3]))
        if phase and unique(S, 2):
            return 0
        best = 100
        for bit in (1, 2, 4):
            if not phase and not bit & early:
                continue
            children = restrict(S, lambda r, bit=bit: r[0] & bit)
            if len(children) == 2:
                best = min(best, 1 + max(adaptive(c, phase) for c in children))
        return best

    now = len({r[2] for r in rows})
    after = max(len({r[2] for r in p}) for p in restrict(rows, lambda r: r[3]))
    early_classes = restrict(rows, lambda r: r[1])
    q = len(early_classes)
    last = max(
        len({r[2] for r in p})
        for cell in early_classes
        for p in restrict(cell, lambda r: r[3])
    )
    assert q <= 2
    mask = [0, 0, 0]
    for k in range(8):
        if all(unique(t, 2) for t in restrict(rows, lambda r, k=k: r[0] & k)):
            mask[0] |= 1 << k
        if all(unique(t, 2) for t in restrict(rows, lambda r, k=k: (r[0] & k, r[3]))):
            mask[1] |= 1 << k
            if all(
                unique(t, 1) for t in restrict(rows, lambda r, k=k: r[0] & k & early)
            ):
                mask[2] |= 1 << k
    cheap = [min(k.bit_count() for k in range(8) if m >> k & 1) for m in mask]
    adapt = [
        adaptive(rows, 1),
        max(adaptive(p, 1) for p in restrict(rows, lambda r: r[3])),
        adaptive(rows, 0),
    ]
    index = [bits(now), bits(after), bits(q) + bits(last)]
    assert all(v <= u <= w for v, u, w in zip(index, adapt, cheap))
    return (tuple(index), tuple(adapt), tuple(cheap)), tuple(mask)


@cache
def terminal_reference(a, b, j):
    return prior.jets.raw(a, b, j, 2, 1)[1][2]


def physical(a, b, j, k):
    L, R = prior.prior.old.prior.tangent(a, b, j)
    g = gcd(*L, *R)
    q = 6**k
    rows = []
    for x, y in product(range(6), repeat=2):
        z = tuple(((u * x + v * y) // g) % q for u, v in zip(L, R))
        earlier = prior.changed(a, b, j, k, (x, y), 0)
        for d in (0, 1):
            final = prior.changed(a, b, j, k, (x, y), d)
            h = terminal_reference(a * 6**d, b * 6**d, j)
            bit = h ^ (final[1][0] if k + d == 1 else 0)
            rows.append(
                (z, x % 2 + 2 * (y % 2) + 4 * d, earlier, final, bit, (x, y, d))
            )
    return rows


def compare(j, k, expected):
    total = Counter()
    examples = {}
    common = [[255] * 3 for _ in range(2)]
    for a, b in product(prior.jets.old.old.VALUES, repeat=2):
        trials = physical(a, b, j, k)
        for h in range(1, j + 1):
            for repeated in range(2):
                counts = []
                for cell in restrict(
                    [x for x in trials if not repeated or x[-1][0] == x[-1][1]],
                    lambda x, h=h: x[0][:h],
                ):
                    raw = [(m, s[:h], v[:h], z) for key, m, s, v, z, which in cell]
                    stats, masks = game(canon(raw))
                    counts.append(stats)
                    for i, m in enumerate(masks):
                        common[repeated][i] &= m
                    total[repeated, stats] += 1
                    examples.setdefault(
                        (repeated, stats),
                        [a, b, h, cell[0][0][:h], [r[-1] for r in cell]],
                    )
                assert max(z[0][0] for z in counts) <= 2
    old_masks = [255, 255]
    for (r, mask, n), v in expected["hist"]:
        old_masks[r] &= mask
    assert old_masks == [v[0] for v in common]
    return {
        "j": j,
        "k": k,
        "prices": sorted(total.items()),
        "examples": sorted(examples.items()),
        "common": common,
    }


def signed():
    from ..twentyseven.marks import lookup

    previous = get("witness")
    cases, _jobs = lookup()
    result = []
    for saved, branch in zip(previous["actions"], cases[::2], strict=True):
        i, index, _, obs, _, _, claims = branch
        assert index == saved["job"]
        n = len(claims) // 2
        must = []
        for t, (left, right) in enumerate(zip(claims[:n], claims[n:])):
            (x, _, u), (y, _, v) = left[0], right[0]
            if x != y or not u & v:
                must.append(t)
        rows = []
        for bit, possible, size, masks in saved["posterior"]:
            for digit, c, answer in possible:
                a, b, j = saved["jet"][:3]
                z = terminal_reference(a + 6 * digit[0], b + 6 * digit[1], j)
                assert obs[z][c] == bit
                rows.append(
                    (
                        z + 2 * int(c == 2) + 4 * int(c == 0),
                        z if must else 0,
                        (z, tuple(map(tuple, answer))),
                        bit,
                    )
                )
        # The immediate target here is the signed action together with the
        # changed vector. The terminal coefficient is needed for the final toggle.
        now = game(canon([(q, u, (v, w), w) for q, u, v, w in rows]), 1)
        result.append({"history": i, "required": must, "fees": now})
    assert len(result) == 77
    return result


def run(times, inputs):
    begin = perf_counter()
    before = get("witness")
    assert json.loads(json.dumps(prior.run({}, inputs))) == before
    times["controls"] = perf_counter() - begin
    start = perf_counter()
    results = []
    for item in before["checks"]:
        results.append(compare(item["j"], item["k"], item))
    times["prices"] = perf_counter() - start
    start = perf_counter()
    acts = signed()
    times["actions"] = perf_counter() - start
    return {"records": results, "actions": acts, "immediate": before["global_masks"]}
