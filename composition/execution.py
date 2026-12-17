"""Charge integer operations separately from structural real graph costs."""

from math import factorial, isqrt

from .eml import Graph, bits, polynomial
from .prime_search import DRESS, EULER, direct, shift, sieve, verify


def arithmetic(coeff, start, n=128):
    d = len(coeff) - 1
    expected = [direct(coeff, x) for x in range(start, start + n)]
    graphs = {}
    for mode in ("direct", "horner"):
        g, root = polynomial(d, mode)
        rows = [g.run({"x": x}) for x in range(start, start + n)]
        if [row[root] for row in rows] != expected:
            raise ArithmeticError("wrong expression")
        graphs[mode] = dict(
            g.compare([root]),
            peak_bits=max(bits(v) for row in rows for v in row),
            slots=len(g.nodes),
            operations=n * g.measure([root])["shared"],
        )
    # Actual initialization by d+1 Horner evaluations and in-place differencing.
    seeds = [g.run({"x": x}) for x in range(start, start + d + 1)]
    peak = max(bits(v) for row in seeds for v in row)
    state = [int(row[root]) for row in seeds]
    for j in range(1, d + 1):
        for i in reversed(range(j, d + 1)):
            state[i] -= state[i - 1]
            peak = max(peak, bits(state[i]))
    if tuple(state) != shift(coeff, start):
        raise ArithmeticError("wrong initial state")
    initial = tuple(state)
    for k in range(n):
        if k:
            for i in range(d):
                state[i] += state[i + 1]
                peak = max(peak, bits(state[i]))
        if state[0] != expected[k]:
            raise ArithmeticError("bad recurrence")
    step = Graph()
    registers = [step.load(str(i)) for i in range(d + 1)]
    updates = [(a + b).index for a, b in zip(registers, registers[1:])]
    init = (d + 1) * graphs["horner"]["arithmetic"]["shared"] + d * (d + 1) // 2
    checks, divisions = verify(expected, sieve(isqrt(max(map(abs, expected)))))
    return dict(
        graphs,
        difference=dict(
            initial=initial,
            setup=init,
            updates=d * (n - 1),
            peak_bits=peak,
            registers=d + 1,
            step=step.compare(updates),
        ),
        verification=dict(divisions=divisions, hits=len(checks)),
    )


def scan(n, bound, mode, early=False):
    """No floating cosine. Full factorial, modular folding, or exact prefix factorial."""
    if n < 1 or bound < 1:
        raise ValueError("positive n and bound required")
    total = products = reductions = 0
    peak = 1
    witness = None
    acc = 1
    p = 2  # 0 and 1 already contribute
    for j in range(2, bound + 1):
        if mode == "incremental":
            acc *= j - 1
            products += 1
            peak = max(peak, acc.bit_length())
        elif mode in ("wilson", "modular", "jones"):
            acc = 1
            for i in range(1, j):
                acc *= i
                products += 1
                peak = max(peak, acc.bit_length())
                if mode == "modular":
                    acc %= j
                    reductions += 1
        else:
            raise ValueError("unknown scan")
        if mode == "wilson":
            bit = int(acc % j == j - 1)
        else:
            square = acc * acc
            peak = max(peak, square.bit_length())
            products += 1
            bit = square % j
        reductions += 1
        total += bit
        p += int(total < n)
        if total == n and witness is None:
            witness = j
            if early:
                break
    if witness != p:
        raise ValueError("scan did not reach nth success")
    return dict(
        value=p,
        candidates=j - 1,
        products=products,
        reductions=reductions,
        peak_bits=peak,
        count_updates=j - 1,
    )


def counting():
    truth = sieve(1024)
    for j in range(2, 1025):
        a = factorial(j - 1)
        if not ((a % j == j - 1) == a**2 % j == (j in truth)):
            raise ArithmeticError("Wilson disagreement")
    runs = {}
    for n in range(1, 11):
        b = n * n
        # The counting formula itself can use p_n-1. Include the success for scans.
        data = {"willans": scan(n, 2**n, "wilson"), "jones": scan(n, max(2, b), "jones")}
        for mode in ("wilson", "jones", "modular", "incremental"):
            data[mode + "_early"] = scan(n, 2**n, mode, True)
        primes = sieve(max(2, b))
        if (
            any(row["value"] != truth[n - 1] for row in data.values())
            or primes[n - 1] != truth[n - 1]
        ):
            raise ArithmeticError("counting disagreement")
        data["sieve"] = dict(
            value=primes[n - 1],
            flag_bytes=max(2, b) + 1,
            writes=sum((b - p * p) // p + 1 for p in primes if p * p <= b),
        )
        runs[n] = data
    return dict(range_checked=1024, primes=len(truth), runs=runs)


def panel():
    return dict(euler=arithmetic(EULER, 40), dress=arithmetic(DRESS, 16), nth=counting())
