"""Finite integer checks for the Ulam radius and parity-address closure."""

import json
from collections import Counter
from math import isqrt


def radius(n, centre=1):
    if n < centre:
        raise ValueError("outside the chart")
    return (isqrt(n - centre) + 1) // 2


def label(a, r, t, centre=1):
    return centre + 4 * r * r + (2 * a - 3) * r + t


def chart(n, centre=1):
    r = radius(n, centre)
    if not r:
        return (0, 0, 0)
    a, offset = divmod(n - centre - (2 * r - 1) ** 2, 2 * r)
    return (a, r, offset + 1 - r)


def path(n, steps, ordinary=False):
    for _ in range(steps):
        yield n
        if n & 1:
            n = 3 * n + 1
            if ordinary:
                continue
        n //= 2
    yield n


def word(n, k):
    return tuple(m & 1 for m in path(n, k - 1))


def guard(bits):
    """Round up only for the final comparison against an integer cap."""
    p = q = cap = 1
    for b in reversed(bits):
        p = 2 * p + b * q
        q *= 1 + 2 * b
        cap = max(cap, (p + q - 1) // q)
    return cap


def traces(k):
    size = 1 << k
    r = size // 8
    costs = [guard(word(n, k)) for n in range(size)]
    records = []
    for centre in (1, 2):
        for ring in (r, r + 1):
            first = (2 * ring - 1) ** 2 + centre
            rows = []
            for a in range(4):
                arc = [label(a, ring, t, centre) for t in range(1 - ring, ring + 1)]
                start = first + 2 * a * ring
                assert arc == list(range(start, start + 2 * ring))
                assert all(
                    chart(n, centre) == (a, ring, n - start + 1 - ring) for n in arc
                )
                rows.append([sum(costs[n % size] <= C for n in arc) for C in (70, 94)])
            total = list(map(sum, zip(*rows)))
            if ring == r:
                assert total == [sum(x <= C for x in costs) for C in (70, 94)]
            records.append(
                {"centre": centre, "ring": ring, "sides": rows, "counts": total}
            )
    return {"bits": k, "records": records}


def forms(bits, ordinary=False):
    """After each date the value is (3**s * start + B) / 2**e."""
    e = s = B = 0
    yield (e, s, B)
    for b in bits:
        if b:
            B = 3 * B + (1 << e)
            s += 1
            if ordinary:
                yield (e, s, B)
        e += 1
        yield (e, s, B)


def dimension_panel(k=10):
    """Class counts and the integer remainder bound for every k-bit prefix."""
    counts = {
        (clock, C): Counter() for clock in (False, True) for C in (1, 2, 10, 70, 94)
    }
    seen = set()
    audits = []
    for n in range(1 << k, 2 << k):
        bits = word(n, k)
        seen.add(bits)
        cap = guard(bits)
        for ordinary in (False, True):
            first = {}
            dates = list(forms(bits, ordinary))[: k + 1]
            positions = list(path(n, k, ordinary))
            for i, (e, s, B) in enumerate(dates):
                assert positions[i] << e == 3**s * n + B
                j = first.setdefault((e % 2, s % 2), i)
                if i == j:
                    continue
                f, u, A = dates[j]
                q = 1 << ((e - f) // 2)
                p = 3 ** ((s - u) // 2)
                D, rem = divmod(B - p * p * A, 1 << f)
                assert rem == 0 and D >= 0
                assert q * q * positions[i] == p * p * positions[j] + D
                gap = q * radius(positions[i]) - p * radius(positions[j])
                slack = max(0, 2 * abs(gap) - p - q)
                assert slack * slack <= D
                audits.append((slack, D, n, int(ordinary), j, i, gap))
            for (clock, C), counter in counts.items():
                if clock == ordinary and cap <= C:
                    counter[len(first)] += 1
    assert len(seen) == 1 << k
    return {
        "dates_after_start": k,
        "distinct_prefixes": len(seen),
        "comparisons": len(audits),
        "largest_excess_D_start_ordinary_dates_gap": max(audits),
        "prefixes_by_classes": [
            [int(clock), C, sorted(v.items())] for (clock, C), v in counts.items()
        ],
    }


def coverage(limit, residue, ordinary):
    levels = (2, 4, 8)
    radial = {q: set() for q in levels}
    joint = {q: set() for q in levels}
    complete = {}
    gaps = Counter()
    seen = 0
    for n in range(residue, limit + 1, 16):
        seen += 1
        radii = [radius(x) for x in path(n, 3, ordinary)]
        if residue == 15 and not ordinary:
            gap = 2 * radii[2] - 3 * radii[0]
            assert abs(gap) <= 2
            gaps[gap] += 1
        for q in levels:
            u = tuple(x % q for x in radii)
            radial[q].add(u)
            joint[q].add((n // 16 % q, *u))
            if len(joint[q]) == q**5:
                complete.setdefault(q, n)
    return {
        "residue_mod_16": residue,
        "shortcut_prefix": "".join(map(str, word(residue, 4))),
        "ordinary": ordinary,
        "starts": seen,
        "two_odd_shortcuts_gap": sorted(gaps.items()),
        "modulus_radial_joint_first_full": [
            [q, len(radial[q]), len(joint[q]), complete.get(q)] for q in levels
        ],
    }


def seams(k):
    modulus = 1 << k
    # The middle label always agrees with 6 in all k chart bits.
    h = 1
    while True:
        r = 1 + h * modulus
        y = label(2, r, 0)
        if radius(y // 2) % 4 == 0:
            break
        h += 1
        if h > 10_000:
            raise AssertionError("finite search budget exceeded")
    assert chart(y) == (2, r, 0) and y % modulus == 6 % modulus
    a, b = [label(0, x, 1) for x in (2, 2 + modulus)]
    assert a % 4 == b % 4 == 0
    assert (radius(b // 4) - radius(a // 4)) % modulus == modulus // 2
    return {
        "bits": k,
        "steps": h,
        "middle": y,
        "final_chart": chart(y // 2),
        "source_pair": [a, b],
        "final_radii": [radius(a // 4), radius(b // 4)],
    }


def panel():
    limit = 1 << 20
    count = 0
    for n in range(4, limit + 1, 4):
        r = radius(n)
        if r % 2 == 0:
            assert radius(n // 4) == r // 2
            count += 1
    return {
        "guard_columns": [70, 94],
        "traces": [traces(k) for k in (8, 10, 12, 16)],
        "classes": dimension_panel(),
        "limit": limit,
        "coverage": [
            coverage(limit, r, ordinary)
            for r, ordinary in ((9, False), (15, False), (15, True))
        ],
        "even_even_checked": count,
        "charts": [[n, *chart(n)] for n in (12, 6, 3, 102, 51)],
        "seams": [seams(k) for k in range(2, 17)],
    }


if __name__ == "__main__":
    print(json.dumps(panel(), sort_keys=True, indent=2))
