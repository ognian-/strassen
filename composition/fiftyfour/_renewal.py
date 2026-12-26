"""Closed calendar surcharges. Omit the terminal seam from the reversed margins."""


def prefix(sequence, budget, unit):
    count = 1
    total = 0
    peak = [0] * (budget + 1)
    yield count, total, peak.copy()
    for a in sequence:
        assert 0 <= a <= unit
        total += a
        count += 1
        floor, r = divmod(total, unit)
        if floor < budget:
            height = min(r, unit - r)
            for b in range(floor + 1, budget + 1):
                peak[b] = max(peak[b], height)
        yield count, total, peak.copy()


def surcharge(h, total, peak, unit, b, cap):
    u = b * unit - total
    lost = 0 if cap == 0 else max(0, u) if cap == 1 else max(0, 2 * u, u + peak[b])
    return 11 * unit * min(h, b) + cap * b * unit - lost


def step(X, a, unit, cap):
    # A true minimax over all retained counts before disclosure.
    return (
        0,
        *[
            min((cap - u) * a + max(x, y + (11 + u) * unit) for u in range(cap + 1))
            for x, y in zip(X[1:], X)
        ],
    )


def bound(b, unit, cap, cycle):
    k = sum(a > 0 for a in cycle)
    if not k or not cap:
        return max(1, (b + len(cycle) - 1) // len(cycle))
    num = b * unit + int(cycle[-1] > 0) + (unit // 2 if cap == 2 and b else 0)
    return max(1, (num + k - 1) // k)


def first(b, unit, cap, cycle):
    """Least positive period count even for a very large budget."""
    if not b or not cap or not any(cycle):
        return bound(b, unit, cap, cycle)
    # At contact S >= b Q, no later prefix can affect the relevant peak.
    # Skip complete cycles of cumulative residues.
    from math import gcd

    total = sum(cycle)
    pos = 0
    peak = 0
    if cap == 2:
        rev = cycle[-2::-1] + cycle[-1:]
        for _ in range(unit // gcd(unit, total)):
            for a in rev:
                pos += a
                if pos >= b * unit:
                    break
                peak = max(peak, min(pos % unit, (-pos) % unit))
            if pos >= b * unit or peak == unit // 2:
                break
    return (b * unit + peak + cycle[-1] + total - 1) // total
