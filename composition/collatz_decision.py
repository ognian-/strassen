"""Sharp guard for the existence of a smaller synchronized shortcut start.

The proof is in campaign53_decision.md. All words are in chronological order.
Run as python -B -m composition.collatz_decision to regenerate the archive.
"""

import json
from collections import Counter
from fractions import Fraction as Q

from .collatz_fractal import offset, peak, walk, word
from .collatz_guard_dimension import panel as dimensions
from .fiftytwo.guard import close

LIMIT = 94


def predecessors():
    """Work backwards until the reference has used the lag's worth of odd steps."""

    def visit(x, remaining, q, high, w):
        if high > LIMIT:
            return
        if not remaining:
            yield w, x, high
            return
        yield from visit(2 * x, remaining, 2 * q, max(high, 2 * q), "0" + w)
        if x % 3 == 2:
            a = (2 * q + 1) / 3
            yield from visit((2 * x - 1) // 3, remaining - 1, a, max(high, a), "1" + w)

    for lag in (3, 4):
        for error in range(1, 3 ** (lag - 1) + 1):
            v = Q(3**lag - error)
            for w, x, high in visit(error, lag, v, v, ""):
                yield lag, error, w, x, high


def forced(v):
    """Equality q=V forces every future candidate bit to be one."""
    assert v.denominator == 1
    x = int(v)
    seen = []
    while x not in seen:
        assert x != 1 and len(seen) < 20
        seen.append(x)
        x = (3 * x - 1) // 2 if x % 2 else x // 2
    return seen + [x]


def terminal_obstruction(lag, v):
    """A forward invariant set disjoint from synchronization."""
    if lag > -2:
        return False
    r = 3 ** (-lag) * v - 1
    assert r.denominator == 1 and r >= 0
    return r <= 2 or (lag == -2 and r in (4, 8))


def continuation(lag, error, w):
    """Exhaust every locally feasible continuation at 94 up to certified leaves."""
    ceiling = Q(LIMIT)
    for bit in map(int, w):
        ceiling = min(Q(LIMIT), (3**bit * ceiling - bit) / 2)
    assert ceiling >= 3**lag - error
    widths = Counter()
    leaves = []

    def advance(h, v, bound, c, b):
        widths[len(c)] += 1
        assert v <= bound and (h, v) != (0, 1)
        if v == bound:
            leaves.append([c, b, "forced ones", forced(v)])
            return
        if terminal_obstruction(h, v):
            leaves.append([c, b, "closed set", h, str(v)])
            return
        if error == 8 and len(c) == 3:
            assert (c, b, h, v) == ("111", "100", 1, 7)
            leaves.append([c, b, "nine-step replacement"])
            return
        # The maximum depth is an assertion, never a truncation rule.
        assert len(c) < 12
        for bit in (0, 1) if c else (1,):
            ref = (1 + bit - v.numerator) % 2
            candidate = c + str(bit)
            reference = b + str(ref)
            wanted = v + Q(3) ** h * (1 - bit)
            nh = h + ref - bit
            nv = (3**ref * wanted - ref) / 2
            cap = min(Q(LIMIT), (3**ref * bound - ref) / 2)
            if nv > cap:
                leaves.append([candidate, reference, "over cap", str(nv), str(cap)])
            elif nv < Q(3) ** nh:
                leaves.append([candidate, reference, "later negative"])
            else:
                advance(nh, nv, cap, candidate, reference)

    advance(lag, Q(3**lag - error), ceiling, "", "")
    return {
        "lag": lag,
        "error": error,
        "incoming": w,
        "ceiling": str(ceiling),
        "widths": [widths[i] for i in range(len(widths))],
        "leaves": leaves,
    }


def lower():
    rows = []
    for lag, error, w, x, high in predecessors():
        a = continuation(lag, error, w)
        a.update(incoming_residue=x, minimum_peak=str(high))
        rows.append(a)
    assert [(r["lag"], r["error"]) for r in rows] == [
        (3, 1),
        (3, 2),
        (3, 8),
        (4, 20),
        (4, 26),
    ]
    # At (3,8), equality before a leading zero would force this cycle.
    return {"branches": rows, "equality_at_19": forced(Q(19))}


def initial_ones():
    """The all-odd prefix leaves V=1 and only two possible positive lags."""
    rows = []
    for lag in range(1, 5):
        h, v = lag, 1
        history = []
        for b in (0, 1, 0, 1, 0):
            c = (1 + b - v) % 2
            need = v + 3**h * (1 - c)
            history.append([h, v, c, need])
            if need >= 142:
                break
            assert v < 3**h
            h += b - c
            assert (3**b * need - b) % 2 == 0
            v = (3**b * need - b) // 2
        if lag <= 2:
            assert (h, v) == (3, 26)
        else:
            assert need == 142
        rows.append(history)
    return rows


def witness(k):
    """Use one of LII's bounded completions after k-1 further triples."""
    tail, other, q, tail_peak, _, _ = close(k)
    suffix = "01010" + "0110010" + "110" * (k - 1) + tail
    z = suffix.count("0")
    h = 3 * z
    bits = "1" * h + suffix
    n = len(bits)
    # Cubed comparison for the deficit potential in the corrected proof.
    # A positive final deficit would require 3**h * P(d0)**3 < 3**(3*z).
    assert 3**h == (3**z) ** 3
    start = -offset(map(int, bits)) * pow(3 ** bits.count("1"), -1, 2**n) % 2**n
    assert start > 3
    x = walk(start, n)
    assert word(x) == tuple(map(int, bits))
    guard = peak(word(x))
    gap = guard - LIMIT
    assert gap == Q(4096, 243) * Q(8, 9) ** (k - 1) * (q - 5)
    assert 0 < gap < 142 - LIMIT and tail_peak <= 70
    date = h + 5
    for difference in (1, 2, 3):
        y = walk(start - difference, n)
        assert x[-1] == y[-1]
        assert x[h][1] - y[h][1] == (1 if difference == 1 else 2)
        assert x[date][1] - y[date][1] == 3
        assert x[date][0] == 27 * y[date][0] + 1
        assert word(y[date:]) == tuple(map(int, "1" * (3 * k + 4) + other))
        for i, ((a, j), (b, l)) in enumerate(zip(x, y, strict=True)):
            assert (3 ** max(0, j - l) * b < 3 ** max(0, l - j) * a) == (i <= date)
    return {
        "k": k,
        "start": str(start),
        "steps": n,
        "zeros": z,
        "initial_ones": h,
        "suffix": suffix,
        "crossing": date,
        "tail_height": str(q),
        "peak_excess": str(gap),
    }


def coverage():
    """Recheck the original finite benchmark with the reference's actual word."""
    out = Counter()
    for k in range(1, 15):
        first = {}
        for start in range(1, 4097):
            x = walk(start, k)
            earlier = first.setdefault(x[-1], start) < start
            p = peak(word(x))
            key = "through70" if p <= 70 else "additional" if p <= LIMIT else "outside"
            out[key] += 1
            if earlier:
                out[key + "_yes"] += 1
    return dict(out)


def minimum_control():
    """Exhaust the preimages for a particular minimum-start obstruction."""
    bits = "10100110010110110110110110110110110110110110101011001111111101111"
    n = len(bits)
    s = bits.count("1")
    start = -offset(map(int, bits)) * pow(3**s, -1, 2**n) % 2**n
    ref = walk(start, n)
    assert word(ref) == tuple(map(int, bits))

    def preimages(x, steps, ones):
        if not ones:
            yield x << steps
            return
        if steps > ones:
            yield from preimages(2 * x, steps - 1, ones)
        if x % 3 == 2:
            yield from preimages((2 * x - 1) // 3, steps - 1, ones - 1)

    starts = list(preimages(ref[-1][0], n, s))
    assert start in starts and len(starts) == len(set(starts))
    cases = []
    for v in sorted(starts, reverse=True):
        candidate = walk(v, n)
        assert candidate[-1] == ref[-1]
        if v < start:
            last = max(
                i
                for i, ((x, j), (y, k)) in enumerate(zip(ref, candidate, strict=True))
                if 3**j * y < 3**k * x
            )
            cases.append([start - v, last, ref[last][1] - candidate[last][1]])
    assert cases[-1] == [17, 6, 3]
    return {
        "word": bits,
        "start": str(start),
        "steps": n,
        "odd": s,
        "endpoint": str(ref[-1][0]),
        "guard": str(peak(word(ref))),
        "class_size": len(starts),
        "smaller_gap_date_lag": cases,
    }


def run():
    return {
        "threshold": LIMIT,
        "lower": lower(),
        "prefix_states": initial_ones(),
        "examples": [witness(k) for k in (1, 2, 3, 7, 10, 20, 50, 100, 250, 512)],
        "benchmark": coverage(),
        "minimum_control": minimum_control(),
        "guard_dimension": dimensions(real_weights=(1000000, 1068542), limit=LIMIT),
    }


if __name__ == "__main__":
    print(json.dumps(run(), indent=2))
