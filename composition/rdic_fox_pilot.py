"""Campaign XI proposal. Fixed digit loops, changing observations and exact power sums."""

import json
from math import comb

from .campaign6 import report_json
from .campaign10 import ARCHIVE
from .ten.digits import BASES, nielsen, route, smith


def observations(loops):
    """Return carry rows in one common integral loop basis, grouped by radix."""
    columns = []
    for n, x, z, y, end in loops:
        if n != end:
            raise ValueError("open route")
        columns.append([a - b for a, b in zip(route(n, x, z), route(n, y, z), strict=True)])
    rows = list(zip(*columns, strict=True))
    if len(rows) != 32 * len(BASES):
        raise ValueError("carry width")
    return {b: rows[32 * j : 32 * (j + 1)] for j, b in enumerate(BASES)}


def select(charts, bases):
    return [row for b in bases for row in charts[b] if any(row)]


def extend(charts, before, extra):
    """Measure the new observation on the integral kernel of a primitive first map."""
    first = select(charts, before)
    second = select(charts, [extra])
    initial = smith(first)
    if any(d != 1 for d in initial):
        raise ValueError("first image must be saturated")
    # Nielsen operations are unimodular on abelianization.
    _, kernel = nielsen(list(zip(*first)))
    restricted = [
        [sum((1 if j > 0 else -1) * row[abs(j) - 1] for j in word) for word in kernel]
        for row in second
    ]
    relative = smith(restricted)
    joint = smith(first + second)
    if initial + relative != joint:
        raise ArithmeticError("kernel restriction disagrees with stacked map")
    return dict(
        before=before, extra=extra, initial_rank=len(initial), new_on_kernel=relative, joint=joint
    )


def survey(record, charts):
    ranks, exceptions = [0], []
    for mask in range(1, 1 << len(BASES)):
        bases = [b for i, b in enumerate(BASES) if mask >> i & 1]
        factors = smith(select(charts, bases))
        ranks.append(len(factors))
        if any(d > 1 for d in factors):
            exceptions.append(dict(bases=bases, nonunits=[d for d in factors if d > 1]))
    if factors != record["smith"]:
        raise ArithmeticError("full observation changed")
    return dict(
        centre=record["centre"],
        loops=len(record["loops"]),
        ranks_by_mask=[ranks[i : i + 16] for i in range(0, len(ranks), 16)],
        exceptions=exceptions,
    )


def reconstruct(powers):
    """Recover counts at 0,...,E from rank and E power sums by Lagrange interpolation."""
    counts = []
    for j in range(len(powers)):
        # Sum the polynomial prod_{k != j} (x-k) over the unknown multiset.
        poly, denominator = [1], 1
        for k in range(len(powers)):
            if k != j:
                poly = [a - k * b for a, b in zip([0] + poly, poly + [0])]
                denominator *= j - k
        count, remainder = divmod(sum(a * b for a, b in zip(poly, powers)), denominator)
        if remainder or count < 0:
            raise ValueError("impossible moments on the specified support")
        counts.append(count)
    return counts


def inverse_control(factors, bound):
    """Use exact predicted Laurent coefficients with (3u/16)^n divided out."""
    if bound < 0 or any(d <= 0 for d in factors):
        raise ValueError("use a nonnegative bound and positive Smith factors")
    exponents = [(d & -d).bit_length() - 1 for d in factors]
    if any(e > bound for e in exponents):
        raise ValueError("outside valuation support")
    powers = [sum(e**n for e in exponents) for n in range(bound + 1)]
    counts = reconstruct(powers)
    if counts != [exponents.count(j) for j in range(bound + 1)]:
        raise ArithmeticError("valuation recovery")
    return dict(rank=powers[0], normalized_coefficients=powers[1:], recovered=counts)


def run():
    records = json.loads((ARCHIVE / "digits.json").read_text())["complexes"]
    charts = {r["centre"]: observations(r["loops"]) for r in records}
    centre = 3085553
    cases = [extend(charts[centre], bases, 10) for bases in ([2, 4, 8], [4, 8, 12])]
    walsh = [[(-1) ** (i & j).bit_count() for i in range(16)] for j in range(16)]
    inverse = dict(
        continued_A=inverse_control(cases[0]["joint"], 2),
        continued_B=inverse_control(cases[1]["joint"], 2),
        base12=inverse_control(smith(select(charts[1524181], [12])), 2),
        walsh16=inverse_control(smith(walsh), 4),
    )
    if inverse["walsh16"]["recovered"] != [comb(4, i) for i in range(5)]:
        raise ArithmeticError("Walsh tensor power")
    return dict(
        mask_bits_low_to_high=BASES,
        survey=[survey(r, charts[r["centre"]]) for r in records],
        continuation=dict(centre=centre, cases=cases),
        inverse_at_two=inverse,
    )


if __name__ == "__main__":
    print(report_json(run()))
