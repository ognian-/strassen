"""LXI. Erasing a reference and its name on the thirteen and seventeen phase plates."""

from functools import cache
from itertools import combinations_with_replacement, product

from ..sixty.movement_phase import DIRS, area, quartet, records
from .aperture import output


@cache
def subjects(p, locate):
    if p == 13:
        return [
            (i, (*[area(m, z, 13) for z in DIRS], 1)) for i, m in enumerate(quartet())
        ]
    return [(u if locate else t, (*r, 1)) for t, u, r in records()]


@cache
def orbit(p, row):
    # Scale the sorted multiset to make its smallest nonzero value one.
    if not any(row):
        return row
    return min(
        tuple(sorted(x * m % p for x in row)) for m in {pow(a, -1, p) for a in row if a}
    )


@cache
def variants(p, row, loss):
    if not loss:
        return (orbit(p, row),)
    return tuple({orbit(p, row[:k] + row[k + 1 :]) for k in range(len(row))})


def first_conflict(p, locate, cols, loss, pilot=1, calibrated=False):
    seen = {}
    for i, (tag, r) in enumerate(subjects(p, locate)):
        row = tuple(sorted(r[c] if c < len(r) - 1 else pilot for c in cols))
        if calibrated:
            options = (
                [row[:k] + row[k + 1 :] for k in range(len(row))] if loss else [row]
            )
        else:
            options = variants(p, row, loss)
        for key in options:
            j = seen.setdefault(key, i)
            if subjects(p, locate)[j][0] != tag:
                return i, j, key
    return None


DIHEDRAL = [
    tuple(2 * ((step * (q // 2) + k) % 8) + (q % 2) for q in range(16))
    for k in range(8)
    for step in (1, -1)
]


def panels(p, n, pilots):
    slots = 14 if p == 13 else 16
    seen = set()
    for cols in combinations_with_replacement(range(slots), n - pilots):
        if not cols:
            continue
        if p == 17:
            if cols[0] >= 2:
                break
            if cols in seen:
                continue
            for t in DIHEDRAL:
                if any(t[i] < 2 for i in cols):
                    seen.add(tuple(sorted(t[i] for i in cols)))
        yield cols + (slots,) * pilots


def prefilter(n, loss):
    return [
        cols
        for cols in panels(17, n, 0)
        if not first_conflict(17, True, cols, loss, calibrated=True)
    ]


def trial(p, locate, loss, withpilot):
    checked = []
    for n in range(1, 8):
        for pilots in range(1, n) if withpilot else [0]:
            count = 0
            for cols in panels(p, n, pilots):
                count += 1
                if locate and loss:
                    physical = cols[: n - pilots]
                    if n - pilots < 5 or (
                        n - pilots == 5 and physical != (0, 5, 5, 7, 11)
                    ):
                        continue
                    if first_conflict(p, locate, physical, loss, calibrated=True):
                        continue
                if not first_conflict(p, locate, cols, loss):
                    return {"panel": cols, "checked": checked + [[n, pilots, count]]}
            checked.append([n, pilots, count])
    raise ValueError


def least_colours(ratios):
    """Least gain-only alphabet. A loop defeats even the full gain."""
    if 1 in ratios:
        return None
    tails = [
        sum(1 << (x * r % 17 - 1) for r in ratios if x * r % 17 < x)
        for x in range(1, 17)
    ]

    def colour(i, classes, cap):
        if i == 16:
            return [[j + 1 for j in range(16) if c >> j & 1] for c in classes]
        for k, c in enumerate(classes):
            if c & tails[i]:
                continue
            trial = classes[:k] + [c | (1 << i)] + classes[k + 1 :]
            answer = colour(i + 1, trial, cap)
            if answer:
                return answer
        if len(classes) < cap:
            return colour(i + 1, classes + [1 << i], cap)
        return None

    for cap in range(1, 17):
        if answer := colour(0, [], cap):
            return answer
    raise ValueError


def conflict_ratios(pilot):
    seen = {}
    conflicts = set()
    cols = (0, 5, 5, 7, 11)
    mixed = set()
    for k, r in subjects(17, True):
        for j, g in product(range(6), range(1, 17)):
            data = [r[c] for c in cols[:j] + cols[j + 1 :]]
            if j < 5:
                data.append(pilot)
            bag = tuple(sorted(g * c % 17 for c in data))
            for h, z, t in seen.get(bag, ()):
                if k == h:
                    continue
                x = z * pow(g, -1, 17) % 17
                edges = mixed if j == 5 or t == 5 else conflicts
                edges.update((x, pow(x, -1, 17)))
            seen.setdefault(bag, []).append((k, g, j))
    return {
        "ratios": sorted(conflicts),
        "loss_confusion": bool(mixed),
        "mixed_ratios": sorted(mixed),
        "before_loss": least_colours(mixed | conflicts),
        "after_loss_surviving": least_colours(conflicts),
        "whole_packet_tags": max(len({k for k, _, _ in v}) for v in seen.values()),
        "quadratic": all(pow(x, 8, 17) == 16 for x in conflicts),
    }


def run():
    eligible = {
        f"{n},{lost}": prefilter(n, lost)
        for n, lost in [(1, False), (2, False), (3, False), (4, True), (5, True)]
    }
    physical = eligible["5,True"]
    assert eligible["1,False"] == eligible["2,False"] == eligible["4,True"] == []
    assert physical == [(0, 5, 5, 7, 11)]
    assert not first_conflict(17, True, physical[0], False)
    clashes = {
        i: first_conflict(17, True, physical[0] + (16,), True, pilot=i)
        for i in range(1, 17)
    }
    assert all(clashes.values())
    tags = [
        i
        for i in range(1, 17)
        if not first_conflict(17, False, (1, 16), False, pilot=i)
    ]
    panels17_13 = [
        [p, loc, l, v, trial(p, loc, l, v)]
        for p, loc in ((13, False), (17, False), (17, True))
        for l, v in product((False, True), repeat=2)
    ]
    extras = {i: conflict_ratios(i) for i in range(1, 17)}
    assert extras[5]["ratios"] == [3, 6]
    assert all(v["ratios"] for v in extras.values())
    assert all(
        first_conflict(13, False, w + (14,), True, pilot=a)
        for a in range(1, 13)
        for w in panels(13, 2, 0)
    )
    return {
        "gain_edges": extras,
        "thirteen_tuned_triples_excluded": 12 * 105,
        "minimum": panels17_13,
        "known_offset_positions": eligible,
        "sixth_clashes": clashes,
        "clean_label_tags": tags,
    }


if __name__ == "__main__":
    output(run)
