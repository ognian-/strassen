"""Recompute the complete exact-alphabet hint census and charge the read port."""

from collections import Counter
from itertools import combinations
from subprocess import check_output

from ..liv_pilot import shells
from ._centertariff import ANTI, FEW, ONE, tariffs
from ._prioritysets import build
from .feedback import check_projection
from .rereads import price

FULL = (1 << 32) - 1
DIGITS = [shells.parity(1 << j) for j in range(5)]


def swap(f, j):
    d = 1 << j
    u = DIGITS[j]
    return (f & u) >> d | ((f & ~u) << d)


def check_sensors(winners):
    legal = set(winners) | {FULL ^ w for w in winners}
    assert len(legal) == 40712
    passed = Counter()
    supports = {}
    reverse = []
    for f in winners:
        differs = [f ^ swap(f, j) for j in range(5)]
        support = sum(1 << j for j, t in enumerate(differs) if t)
        supports[f] = support
        # Both extremal selections of a corrupted output must work. They
        # also supply compatible books for all the intermediate outcomes.
        for j, t in enumerate(differs):
            ok = (f | t) in legal and (f & ~t) in legal
            assert ok == (not t)
            if ok:
                passed[j] += 1
        danger = 0
        for d in differs:
            danger |= d
        assert (f | danger) not in legal or (f & ~danger) not in legal
        opposite = f
        for j in range(5):
            if support >> j & 1:
                opposite = swap(opposite, j)
        assert f != opposite
        if f == FULL ^ opposite:
            reverse.append(f)
    assert reverse == [ANTI, 3913985384]
    return supports, {
        "fixed_single_bad_digit": sorted(passed.items()),
        "any_one": 0,
        "antisymmetric": reverse,
    }


def raw_calculations(hints):
    data = "".join(f"{h}\n" for h in hints)
    answers = []
    for tag in ("centerprice", "_centergates"):
        with build(tag) as exe:
            lines = check_output([exe], input=data, text=True).splitlines()
        assert len(lines) == 1 + len(hints)
        answers.append(lines)
    return answers


def table(rows, hints):
    tree, ands = rows
    counts = [list(map(int, x[0].split())) for x in rows]
    supports, errors = check_sensors(hints)
    profiles = {}
    for mask, line, gates in zip(hints, tree[1:], ands[1:], strict=True):
        pair = []
        for part in line.split("|"):
            values = list(map(int, part.split()))
            assert len(values) % 3 == 0
            pair.append(values)
        profiles[mask] = [supports[mask], int(gates), *pair]
    one = {
        a ^ (b & c)
        for a in map(shells.parity, range(32))
        for b, c in combinations(map(shells.parity, range(1, 32)), 2)
    }
    assert (
        one.intersection(hints)
        == {f for f, (_, k, *_) in profiles.items() if k == 1}
        == {ONE}
    )
    stats = []
    for j in (2, 3):
        data = {f: t[j] for f, t in profiles.items()}
        minima = []
        for index in (0, -2, -1):
            record = min(w[index] for w in data.values())
            assert [f for f, p in data.items() if p[index] == record] == [FEW]
            minima.append(record)
        stats.append(
            {
                "minima": minima,
                "depths": sorted(Counter(x[0] for x in data.values()).items()),
                "profile_lengths": sorted(
                    Counter(len(x) // 3 for x in data.values()).items()
                ),
            }
        )
    named = sorted(
        {
            FEW,
            ONE,
            *errors["antisymmetric"],
            *(f for f, x in supports.items() if x != 31),
        }
    )
    assert len(named) == 5
    verify = {}
    for word in named:
        groups = [[x for x in range(32) if word >> x & 1 == j] for j in range(2)]
        proof = []
        for error in (False, True):
            _, front = price(groups, 5, error)
            values = profiles[word][2 + error]
            # The truthful optimum can change at a cap that leaves storage unchanged.
            assert [(r[0], r[1]) for r in front] == [
                (values[i], values[i + 1])
                for i in range(0, len(values), 3)
                if not i or values[i + 1] < values[i - 2]
            ]
            if word == FEW:
                assert sum(h * n for h, n in front[0][3]) == values[2]
            proof.append(front)
        verify[str(word)] = proof
    return named, {
        "state_counts": counts,
        "persistent": errors,
        "trees": stats,
        "products": sorted(Counter(row[1] for row in profiles.values()).items()),
        "profiles": [[f, *values] for f, values in profiles.items()],
        "witnesses": verify,
    }


def run(times, inputs):
    board = shells.panel(False)
    winners, meta = shells.census(board)
    assert len(winners) == 20356
    assert (
        meta["sha256"]
        == "d1f1147e5248e8f960ae9122cff39a1312fd30badc95e1e7d86bcd99a99f9753"
    )
    hints = sorted(winners)
    for k in (4, 5):
        check_projection(k)
    named, results = table(raw_calculations(hints), hints)
    return {"pilot": meta, **tariffs(board, named), **results}
