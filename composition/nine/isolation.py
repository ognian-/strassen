"""Equal-work comparison with a verifier shared inside each policy."""

from subprocess import run as command
from tempfile import TemporaryDirectory

from ..digit_pilot import edits, small_divisor
from ..prime_search import sieve
from .matrix import build

METHODS = ("natural", "count", "positions", "signed", "power", "double", "diagonal")
COSTS = ("chart", "reads", "features", "sorting", "cache", "divisions", "sieve")
BUDGETS = (700, 1200, 4000, 8000, 16000, 24000)


def certificates(n, primes):
    if small_divisor(n, primes):
        raise ArithmeticError("centre")
    points = [(n + u, small_divisor(n + u, primes)) for row in edits(n, 10) for u in row]
    if len(points) != 62 or any(not 1 < p < x or x % p for x, p in points):
        raise ArithmeticError("boundary")
    return points


def parse(out, wall, times):
    result = []
    certs = {}
    primes = sieve(3200)
    expected = [
        (lo, q, i) for lo in (1 << 20, 1 << 21) for q in (31, 97) for i in range(len(METHODS))
    ]
    groups = {}
    for row, timing, key in zip(out.splitlines(), wall.splitlines(), expected, strict=True):
        lo, q, i, n, initial, total, last, checks, reused, unblocked, *data = map(int, row.split())
        if (lo, q, i) != key or total != sum(data[:7]):
            raise ArithmeticError("ledger")
        costs = dict(zip(COSTS, data[:7]))
        budgets = [data[j : j + 3] for j in range(7, 25, 3)]
        if tuple(r[0] for r in budgets) != BUDGETS:
            raise ArithmeticError("budgets")
        hits, *ids = data[25:]
        if len(set(ids)) != hits or set(ids) != groups.setdefault(lo, set(ids)):
            raise ArithmeticError("labels")
        for v in ids:
            if v not in certs:
                certs[v] = certificates(v, primes)
        times[f"{lo}-{q}-{METHODS[i]}"] = list(map(float, timing.split()))
        result.append(
            dict(
                lo=lo,
                screen=q,
                method=METHODS[i],
                n=n,
                setup=initial,
                total=total,
                last=last,
                costs=costs,
                budgets=budgets,
                checks=checks,
                reused=reused,
                unblocked=unblocked,
                isolated=ids,
            )
        )
    return dict(policies=result, boundaries=certs)


def run(times, inputs):
    with TemporaryDirectory() as folder:
        result = command([build(folder, "isolation")], text=True, capture_output=True, check=True)
    return parse(result.stdout, result.stderr, times)
