"""FRACTRAN calibration only. No inputs after transition 4096."""

from itertools import combinations
from math import prod

# Independently given operands. Register changes use the indicated named
# coordinates only. Nothing here infers a register vector from an input integer.
FRACTIONS = (
    (17, 91),
    (78, 85),
    (19, 51),
    (23, 38),
    (29, 33),
    (77, 29),
    (95, 23),
    (77, 19),
    (1, 17),
    (11, 13),
    (13, 11),
    (15, 2),
    (1, 7),
    (55, 1),
)
AXES = (2, 3, 5, 7, 11, 13, 17, 19, 23, 29)
CHANGES = (
    ((7, 13), (17,)),
    ((5, 17), (2, 3, 13)),
    ((3, 17), (19,)),
    ((2, 19), (23,)),
    ((3, 11), (29,)),
    ((29,), (7, 11)),
    ((23,), (5, 19)),
    ((19,), (7, 11)),
    ((17,), ()),
    ((13,), (11,)),
    ((11,), (13,)),
    ((2,), (3, 5)),
    ((7,), ()),
    ((), (5, 11)),
)
NEEDS = tuple(tuple(AXES.index(j) for j in req) for req, _ in CHANGES)
DELTA = tuple(
    tuple(int(j in new) - int(j in req) for j in AXES) for req, new in CHANGES
)


def enabled(state):
    return tuple(i for i, req in enumerate(NEEDS, 1) if all(state[j] for j in req))


def clip(state, cap):
    return tuple(min(r, cap) for r in state)


def step(state, i):
    v = tuple(x + d for x, d in zip(state, DELTA[i - 1]))
    assert min(v) >= 0
    return v


def event(state):
    return state[0] > 0 and not any(state[1:])


def replay(t=4096):
    assert [(prod(add), prod(sub)) for sub, add in CHANGES] == list(FRACTIONS)
    numbers = [2]
    register = [(1,) + (0,) * 9]
    words = []
    outputs = []
    for _ in range(t):
        value = numbers[-1]
        possible = tuple(
            i for i, (a, b) in enumerate(FRACTIONS, 1) if a * value % b == 0
        )
        assert possible == enabled(register[-1])
        i = possible[0]
        a, b = FRACTIONS[i - 1]
        n = a * value // b
        v = step(register[-1], i)
        assert prod(k**x for k, x in zip(AXES, v)) == n
        is_power = n > 1 and n & (n - 1) == 0
        assert is_power == event(v) and (not is_power or n.bit_length() == v[0] + 1)
        numbers.append(n)
        register.append(v)
        words.append(i)
        outputs.append(v[0] if is_power else 0)
    return numbers, register, tuple(words), tuple(outputs)


def first_conflict(keys, targets):
    seen = {}
    for i, k in enumerate(keys):
        j = seen.setdefault(k, i)
        if targets[i] != targets[j]:
            d = next(
                a for a, (x, y) in enumerate(zip(targets[j], targets[i]), 1) if x != y
            )
            return [j, i, d]
    return None


def minimum(profiles, targets):
    """Minimum common scalar cap on the indicated finite start population."""
    lo, hi = -1, max(max(v) for v in profiles)
    assert not first_conflict(profiles, targets)
    while hi - lo > 1:
        m = (lo + hi) // 2
        keys = (clip(v, m) for v in profiles)
        if first_conflict(keys, targets):
            lo = m
        else:
            hi = m
    return hi


def windows(register, words, arrival, h):
    n = len(words) + 1 - h
    raw = register[:n]
    flags = tuple(map(bool, arrival))
    targets = {
        k: [a[i : i + h] for i in range(n)]
        for k, a in (("rules", words), ("events", flags), ("exponents", arrival))
    }
    targets["joint"] = list(zip(targets["rules"], targets["events"]))
    keys = {
        "live": [clip(s, 1) for s in raw],
        "enabled": [enabled(s) for s in raw],
        "cap": [clip(s, h + 1) for s in raw],
    }
    for i, k in enumerate(keys["cap"]):
        assert enabled(k) == enabled(raw[i])
    conflicts = {
        name: {
            obs: first_conflict(k, t) for obs, t in targets.items() if obs != "joint"
        }
        for name, k in keys.items()
    }
    assert conflicts["cap"]["rules"] is None and conflicts["cap"]["events"] is None
    caps = {name: minimum(raw, t) for name, t in targets.items()}
    fixed = len(words) + 1 - 128
    same = targets["joint"][:fixed]
    return {
        "h": h,
        "windows": n,
        "fixed_joint": len(set(same)),
        "fixed_cap": minimum(register[:fixed], same),
        "classes": {k: len(set(v)) for k, v in {**keys, **targets, "raw": raw}.items()},
        "caps": caps,
        "collisions": conflicts,
    }


def triple(words):
    """A fixed population for all horizon comparisons, even shorter ones."""
    population = len(words) - 128 + 1
    full = (1 << population) - 1
    rows = []
    for pos in range(128):
        current = {}
        for i in range(population):
            k = words[i + pos]
            current[k] = current.get(k, 0) | (1 << i)
        for a, b in combinations(range(pos), 2):
            for x, A in sorted(rows[a].items()):
                for y, B in sorted(rows[b].items()):
                    if not A & B:
                        continue
                    for z, C in sorted(current.items()):
                        if A & B & C or not (A & C and B & C):
                            continue
                        pairs = (B & C, A & C, A & B)
                        count = (
                            full & ~((full ^ A) | (full ^ B) | (full ^ C))
                        ).bit_count()
                        assert count == 0
                        assert (
                            population
                            - sum((full ^ v).bit_count() for v in (A, B, C))
                            + sum(
                                (full ^ (u | v)).bit_count()
                                for u, v in combinations([A, B, C], 2)
                            )
                            - (full ^ (A | B | C)).bit_count()
                        ) == count
                        direct = [
                            sum(
                                words[i + j] == k
                                for j, k in zip((a, b, pos), (x, y, z))
                            )
                            for i in range(population)
                        ]
                        assert max(direct) == 2 and direct.count(2) == sum(
                            v.bit_count() for v in pairs
                        )
                        return {
                            "starts": population,
                            "offsets": [a, b, pos],
                            "indices": [x, y, z],
                            "deletion_counts": [v.bit_count() for v in pairs],
                            "witnesses": [(v & -v).bit_length() - 1 for v in pairs],
                            "minimum_excess": 1,
                            "ties": direct.count(2),
                        }
        rows.append(current)
    raise AssertionError("no jointly inconsistent triple")


def run():
    numbers, register, word, arrivals = replay()
    hits = [(i, x) for i, x in enumerate(arrivals, 1) if x]
    assert hits == [(19, 2), (69, 3), (281, 5), (710, 7), (2375, 11), (3893, 13)]
    assert numbers[:7] == [2, 15, 825, 725, 1925, 2275, 425]
    assert enabled(register[2]) == (5, 11, 14)
    # Test every boundary and possible remaining length. Beyond the current
    # maximum both sides are exact since each coordinate increases by at most one.
    for i, rule in enumerate(word):
        for h in range(1, min(128, len(word) - i, max(register[i])) + 1):
            capped = clip(register[i], h + 1)
            assert enabled(capped)[0] == rule
            assert clip(step(capped, rule), h) == clip(register[i + 1], h)
    fixed = len(word) + 1 - 128
    pair = None
    for h in range(1, 129):
        keys = [word[i : i + h] for i in range(fixed)]
        if len(set(keys)) == fixed:
            break
        found = {}
        for i, k in enumerate(keys):
            if k in found:
                pair = [found[k], i]
                break
            found[k] = i
    assert pair and word[pair[0] + h - 1] != word[pair[1] + h - 1]
    return {
        "steps": len(word),
        "first": numbers[:7],
        "events": hits,
        "unique_rules": h,
        "fixed_starts": fixed,
        "last_tie": pair,
        "peak_bits": max(numbers).bit_length(),
        "priority_tests": sum(word),
        "windows": [windows(register, word, arrivals, 1 << i) for i in range(8)],
        "triple": triple(word),
    }
