"""Reindexings allowed by the actual octonion multiplication table."""

from collections import Counter
from functools import reduce
from itertools import combinations
from operator import or_

import numpy as np

from ..fortyseven.common import past
from ..sixty.choicesbase import emit
from .spinorgames import bank, histories
from .spinorplanes import T


def combine(masks):
    return reduce(or_, masks, 0)


def solve(menus, target):
    # One physical choice per essential mask. Repeating an address can
    # never improve a minimum, so the one optional slot is unrestricted.
    systems = [sorted(m.items()) for m in menus]
    systems.sort(key=len)
    suffix = [0]
    for m in reversed(systems):
        suffix.append(suffix[-1] | combine(x for x, _ in m))
    states = Counter()

    def rec(k, need):
        if not need:
            return []
        r = len(systems) - k
        if suffix[r] & need != need:
            return None
        states[k] += 1
        tried = set()
        for x, address in systems[k]:
            rest = need & ~x
            if rest in tried:
                continue
            tried.add(rest)
            tail = rec(k + 1, rest)
            if tail is not None:
                return [address, *tail]
        return None

    sol = rec(0, target)
    return sol, sum(states.values())


def profiles(labels, shifts, tape, frames, allowed):
    # The first 21 comparisons separate pairs of equal shift.
    pairs = [(i, j, 1) for i, j in shifts]
    pairs.extend(
        (i, j, 1) for i, j in combinations(range(21), 2) if (i, j) not in shifts
    )
    pairs.extend((i, j, -1) for i in range(21) for j in range(i, 21))
    assert len(pairs) == 441
    within = (1 << len(shifts)) - 1
    full = (1 << len(pairs)) - 1
    menus = {}
    i, j, d = np.asarray(pairs).T
    for b in allowed:
        r = frames[b][0]
        order = [labels.index(tuple(sorted((r[a], r[b])))) for a, b in labels]
        X = tape[order]
        success = np.packbits((X[i] != d[:, None] * X[j]).T, axis=1, bitorder="little")
        profile = {}
        for address, mask in enumerate(success):
            z = int.from_bytes(mask, "little")
            if z:
                profile.setdefault(z & within, {}).setdefault(z, (b, address))
        assert sorted(map(len, profile.values())) == [1, 3, 3, 3, 6, 6]
        menus[b] = profile
    return within, full, menus


def selected(available, k, price, within):
    doubles = sorted(m for m in available if m.bit_count() == 4)
    singles = sorted(m for m in available if m.bit_count() == 2)
    for count in range(max(14 - price, 5), min(len(doubles), price) + 1):
        if k == 4 and count == 6:
            # At exact equality six doubles plus two singles cannot work
            # by the signed singleton obstruction in the chapter.
            continue
        for d in combinations(doubles, count):
            for r in range(max(0, 14 - 2 * count), price - count + 1):
                for s in combinations(singles, r):
                    if combine(d + s) == within:
                        yield d + s


def test(allowed, profiles, within, full, k, price):
    ways = Counter()
    plans = []
    valid = 0
    for rest in combinations(allowed[1:], k - 1):
        group = [0, *rest]
        at = {}
        for b in group:
            for m, by in profiles[b].items():
                at.setdefault(m, {}).update(by)
        if combine(at) != within:
            continue
        valid += 1
        all_options = {x: a for q in at.values() for x, a in q.items()}
        for need in selected(at, k, price, within):
            extra = price - len(need)
            # If at least one selection must add another informative
            # split, enforce that split in need. Otherwise keep a free slot.
            choices = [at[m] for m in need] + [all_options] * extra
            sol, visited = solve(choices, full)
            ways["selections"] += 1
            ways["states"] += visited
            if sol:
                plans.append([group, sol])
                ways["successes"] += 1
                break
    return {
        "size": k,
        "price": price,
        "valid": valid,
        "counts": dict(ways),
        "successes": len(plans),
        "first": plans[:1],
    }


def adaptive(readings):
    # A backup address in the very same placement emulates each test.
    # Once a further placement has been chosen only it and the original
    # may be used on this branch.
    actions = []
    for b, vals in readings.items():
        by = {}
        for i, col in enumerate(vals.T):
            if not col.any():
                continue
            u = tuple(map(int, col))
            key = max(u, tuple(-v for v in u))
            by.setdefault(key, []).append((i, 1 if u == key else -1))
        for v, locs in by.items():
            if len(locs) >= 2:
                actions.append((b, locs[:2], v + tuple(-x for x in v)))

    def tree(pop, d, left):
        if len(pop) == 1:
            return pop[0]
        if len(pop) > 3**d:
            return None
        tries = []
        for b, locs, v in actions:
            if left and b not in (0, left):
                continue
            branches = {}
            for h in pop:
                branches.setdefault(v[h], []).append(h)
            maximum = max(map(len, branches.values()))
            if maximum > 3 ** (d - 1):
                continue
            tries.append((maximum, b, locs, branches))
        for _, b, locs, branches in sorted(tries, key=lambda x: x[0]):
            out = []
            for x, c in sorted(branches.items(), key=lambda p: -len(p[1])):
                t = tree(c, d - 1, left or b)
                if t is None:
                    break
                out.append([x, t])
            else:
                return [b, locs, out]
        return None

    result = tree(list(range(42)), 4, 0)
    assert result is not None
    return result


def run():
    labels, matrices, frames = histories()
    signed = past(61, "spinorgames")
    flags = past(61, "spinorflags")
    allowed = []
    for i, (r, p, u, sign, _, _) in enumerate(frames):
        auto = np.array_equal(T[np.ix_(r, r, r)], T)
        assert auto == (sign == frames[0][3])
        if auto:
            allowed.append(i)
    assert len(allowed) == 21 and allowed[0] == 0
    assert {frames[i][1] for i in allowed} == set(range(21))
    tape = np.zeros((21, 392), dtype=int)
    for i, v in enumerate(signed["banks"]["recursive"]["tapes"]):
        for j, n in v:
            tape[i, j] = n
    shifts = [tuple(q) for q in flags["placements"]["obligations"]]
    within, full, menus = profiles(labels, shifts, tape, frames, allowed)
    prices = [test(allowed, menus, within, full, k, n) for k, n in [(3, 9), (4, 8)]]
    old = [(0, j) for j in flags["bank"]["selected"]]
    tests = {
        "after_three": old + [(11, 133), (11, 103), (11, 5), (20, 133), (20, 103)],
        "after_four": old + [(11, 103), (20, 133), (20, 103), (104, 103)],
    }
    tests.update({str(q["size"]): q["first"][0][1] for q in prices})
    A, B, C = bank("recursive")
    readings = {}
    for b in allowed:
        r = frames[b][0]
        xa, xb, xc = [p[:, r, :][:, :, r].reshape(392, 64) for p in (A, B, C)]
        raw = (matrices.reshape(21, 64) @ xa.T) * (
            matrices.transpose(0, 2, 1).reshape(21, 64) @ xb.T
        )
        assert np.array_equal(
            raw @ xc, np.tile(np.eye(8, dtype=int).reshape(1, 64), (21, 1))
        )
        order = [labels.index(tuple(sorted((r[i], r[j])))) for i, j in labels]
        assert np.array_equal(raw, tape[order])
        assert all(len(set(abs(v)) - {0}) <= 1 for v in raw.T)
        readings[b] = raw
    for terms in tests.values():
        P = np.stack([readings[b][:, j] for b, j in terms], axis=1)
        assert len({tuple(v) for v in np.vstack((P, -P))}) == 42
    return {
        "allowed": allowed,
        "prices": prices,
        "fixed": tests,
        "adaptive": adaptive({b: readings[b] for b in (0, 37, 99)}),
    }


if __name__ == "__main__":
    emit(run)
