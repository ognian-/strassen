"""Small complete polynomial panels with exact arithmetic, root screens and independent labels."""

from fractions import Fraction
from itertools import combinations
from math import comb, isqrt, prod
from statistics import median
from time import perf_counter_ns

from .ownership import schedule, union_all

EULER = (41, 2, 2)
DRESS = (-57347, 3694, 11638, 0, -526, 0, 10)
STARTS = {"quadratic": (512, 1448, 2660), "cubic": (64, 128, 192)}
METHODS = ("constant", "root", "single", "pair", "triple", "spectral", "squares", "union")


def sieve(n):
    table = bytearray([1]) * (n + 1)
    table[:2] = b"\x00\x00"
    for p in range(2, isqrt(n) + 1):
        if table[p]:
            table[p * p :: p] = bytes((n - p * p) // p + 1)
    return [i for i in range(2, n + 1) if table[i]]


def choose(x, k):
    return comb(x, k) if x >= 0 else (-1) ** k * comb(k - x - 1, k)


def newton(coeff, x):
    return sum(c * choose(x, j) for j, c in enumerate(coeff))


def shift(coeff, t):
    return tuple(newton(coeff[i:], t) for i in range(len(coeff)))


def differences(values):
    out = []
    while values:
        out.append(values[0])
        values = [b - a for a, b in zip(values, values[1:])]
    return tuple(out)


def canonical(coeff):
    """Univariate translation, reflection and overall sign orbit via the leading two terms."""
    d = len(coeff) - 1
    if d < 1 or not coeff[-1]:
        raise ValueError("positive degree required")
    variants = []
    for direction in (1, -1):
        v = differences([newton(coeff, direction * i) for i in range(d + 1)])
        if v[-1] < 0:
            v = tuple(-x for x in v)
        variants.append(shift(v, -(v[-2] // v[-1])))
    return min(variants)


def walk(coeff, start, n):
    state = list(shift(coeff, start))
    for k in range(n):
        if k:
            for j in range(len(state) - 1):
                state[j] += state[j + 1]
        yield state[0]


def direct(coeff, x):
    if coeff == EULER:
        return x * x + x + 41
    if coeff != DRESS:
        raise ValueError("unknown control")
    y, r = divmod(
        x**6 - 15 * x**5 - 1493 * x**4 + 9243 * x**3 + 401884 * x * x - 143652 * x - 4128984, 72
    )
    if r:
        raise ArithmeticError("nonintegral")
    return y


def eligible_masks(values, primes):
    return tuple(
        sum(1 << i for i, v in enumerate(values) if abs(v) > p and v % p == 0) for p in primes
    )


def verify(values, primes, skip=0):
    """Trial division by a supplied complete prime list through sqrt(max)."""
    hits, divisions = [], 0
    for i, x in enumerate(values):
        n = abs(x)
        if n < 2 or skip >> i & 1:
            continue
        composite = False
        for p in primes:
            if p * p > n:
                break
            divisions += 1
            if n % p == 0:
                composite = True
                break
        if not composite:
            hits.append(i)
    return hits, divisions


def controls():
    out = {}
    for coeff, a, b in ((EULER, 0, 39), (DRESS, -42, 15)):
        vals = list(walk(coeff, a, b - a + 129))
        if vals != [direct(coeff, x) for x in range(a, b + 129)]:
            raise ArithmeticError("difference error")
        run, test = vals[:-128], vals[-128:]
        ps = sieve(isqrt(max(map(abs, vals))))
        hits, _ = verify(run, ps)
        actual, divisions = verify(test, ps)
        if len(set(map(abs, run))) != len(run) or len(hits) != len(run) or 0 in actual:
            raise ArithmeticError("control does not match")
        rows = []
        for bound in (97, 199):
            masks = eligible_masks(test, sieve(bound))
            if coeff == DRESS:
                for p, mask in zip(sieve(bound), masks):
                    period = 72 * p if p in (2, 3) else p
                    roots = {x for x in range(period) if 72 * direct(coeff, x) % (72 * p) == 0}
                    if mask != sum(
                        1 << i
                        for i, v in enumerate(test)
                        if abs(v) > p and (b + 1 + i) % period in roots
                    ):
                        raise ArithmeticError("denominator guard")
            counts = [sum(a >> i & 1 for a in masks) for i in range(128)]
            t = [sum(comb(r, j) for r in counts) for j in range(1, max(counts) + 1)]
            rows.append(dict(bound=bound, layers=t, survivors=counts.count(0)))
        out[str(a)] = dict(
            run=len(run),
            negative=sum(x < 0 for x in run),
            next=test[0],
            initial=shift(coeff, a),
            actual=len(actual),
            windows=rows,
            verify_divisions=divisions,
        )
    return out


def family(name, c):
    if name not in STARTS:
        raise ValueError("unknown family")
    return (c, 2, 2) if name == "quadratic" else (c, 0, 6, 6)


def base(name, x):
    return x * x + x if name == "quadratic" else x**3 - x


def screens(name, start, primes):
    # The panels have strictly positive values greater than every test prime.
    if start < 1 or base(name, start) + 1 <= max(primes):
        raise ValueError("use guarded masks on this interval")
    tables = []
    for p in primes:
        roots, masks = [0] * p, [0] * p
        for x in range(p):
            k = -base(name, x) % p
            roots[k] += 1
            for i in range((x - start) % p, 64, p):
                masks[k] |= 1 << i
        tables.append((p, roots, masks))
    return tables


def score(masks, method):
    if method == "union":
        return -union_all(masks).bit_count()
    active = [a for a in masks if a]
    first = sum(map(int.bit_count, active))
    if method == "single":
        return -first
    if method == "spectral":
        # Off-diagonal half of tr(G^2), normalized to unit columns.
        return sum(
            Fraction((a & b).bit_count() ** 2, a.bit_count() * b.bit_count())
            for a, b in combinations(active, 2)
        )
    if method == "squares":
        return sum((a & b).bit_count() ** 2 for a, b in combinations(active, 2))
    pairs = sum((a & b).bit_count() for a, b in combinations(active, 2))
    if method == "pair":
        return pairs - first
    if method == "triple":
        return pairs - first - sum((a & b & c).bit_count() for a, b, c in combinations(active, 3))
    raise ValueError("unknown geometry")


def plan(name, start, method, retain=False):
    constants = range(1, 256, 2)
    if method == "constant":
        return (list(constants), {}) if retain else list(constants)
    ps = sieve(31)[1:]
    saved = {}
    if method == "root":
        # Common denominator. No window masks are needed.
        tables = []
        for p in ps:
            ok = [p] * p
            for x in range(p):
                ok[-base(name, x) % p] -= 1
            tables.append((p, ok))
        scores = {c: prod(ok[c % p] for p, ok in tables) for c in constants}
    else:
        tables = screens(name, start, ps)
        saved = {c: tuple(a[c % p] for p, _, a in tables) for c in constants}
        scores = {c: score(row, method) for c, row in saved.items()}
    ranked = sorted(constants, key=lambda c: (-scores[c], c))
    return (ranked, saved) if retain else ranked


def segmented(values):
    """Independent ordinary interval sieve and membership lookup."""
    lo, hi = min(values), max(values)
    if lo < 2:
        raise ValueError("positive panel required")
    flags = bytearray([1]) * (hi - lo + 1)
    for p in sieve(isqrt(hi)):
        start = max(p * p, (lo + p - 1) // p * p)
        if start <= hi:
            flags[start - lo :: p] = bytes((hi - start) // p + 1)
    return [i for i, v in enumerate(values) if flags[v - lo]]


def labels(name, start):
    values = [base(name, x) + c for c in range(1, 256, 2) for x in range(start, start + 64)]
    hits = set(segmented(values))
    return {2 * i + 1: [k for k in range(64) if i * 64 + k in hits] for i in range(128)}


def run_length(hits):
    best = current = 0
    last = -2
    for i in hits:
        current = current + 1 if i == last + 1 else 1
        best = max(best, current)
        last = i
    return best


def execute(name, start, chosen, ordinary=False, saved=None):
    values = [list(walk(family(name, c), start, 64)) for c in chosen]
    if ordinary:
        return segmented([v for row in values for v in row])
    ps = sieve(isqrt(max(row[-1] for row in values)))
    out = []
    remaining = [p for p in ps if p > 31] if saved else ps
    for c, row in zip(chosen, values):
        if saved:
            out.append(verify(row, remaining, union_all(saved[c])))
        else:
            out.append(verify(row, ps))
    return out


def transfer(name, start):
    """Schedule each candidate from its preceding 64 inputs. Measure regret on this one."""
    ps = sieve(31)[1:]
    now = screens(name, start, ps)
    earlier = screens(name, start - 64, ps) if start >= 128 else None
    if earlier is None:
        return None
    costs = dict(fixed=0, greedy=0, transferred=0, oracle=0)
    for c in range(1, 256, 2):
        a, b = (tuple(row[c % p] for p, _, row in t) for t in (earlier, now))
        if b != eligible_masks(list(walk(family(name, c), start, 64)), ps):
            raise ArithmeticError("root masks disagree")
        costs["oracle"] += schedule(64, b)["cost"]
        for key, order in (
            ("fixed", range(len(ps))),
            ("greedy", sorted(range(len(ps)), key=lambda i: -a[i].bit_count())),
            ("transferred", schedule(64, a)["order"]),
        ):
            live = (1 << 64) - 1
            for i in order:
                costs[key] += live.bit_count()
                live &= ~b[i]
    return costs


def contest(name, start):
    ranks = {k: plan(name, start, k) for k in METHODS}
    keys = {canonical(family(name, c)) for c in range(1, 256, 2)}
    if len(keys) != 128:
        raise ArithmeticError("duplicate orbits")
    truth = labels(name, start)
    report = {}
    for method, order in ranks.items():
        chosen = order[:8]
        _, saved = plan(name, start, method, True)
        checks = execute(name, start, chosen, saved=saved)
        if saved and any(
            saved[c] != eligible_masks(list(walk(family(name, c), start, 64)), sieve(31)[1:])
            for c in chosen
        ):
            raise ArithmeticError("incorrect reuse")
        filtered = [c for c in order if not (name == "cubic" and c % 3 == 0)][:8]
        seen = set()
        for c, (hits, _) in zip(chosen, checks):
            if truth[c] != hits:
                raise ArithmeticError("independent classification mismatch")
            seen.update(base(name, start + i) + c for i in hits)
        report[method] = dict(
            chosen=chosen,
            distinct=len(seen),
            hits=sum(len(truth[c]) for c in chosen),
            longest=max(run_length(truth[c]) for c in chosen),
            divisions=sum(v for _, v in checks),
            guarded_distinct=len({base(name, start + i) + c for c in filtered for i in truth[c]}),
        )
    return dict(
        name=name,
        start=start,
        held_out=start != STARTS[name][0],
        bounds=[base(name, start) + 1, base(name, start + 63) + 255],
        methods=report,
        all_yields=list(map(len, truth.values())),
        transfer=transfer(name, start),
    )


def benchmark(repeats=5):
    """Wall time is a separate local observation. Include scoring, setup and verification."""

    def measure(f):
        samples = []
        for _ in range(repeats):
            before = perf_counter_ns()
            f()
            samples.append(perf_counter_ns() - before)
        return median(samples)

    for name, starts in STARTS.items():
        for start in starts[1:]:
            for method in METHODS:
                chosen = plan(name, start, method)[:8]

                def pipeline():
                    order, saved = plan(name, start, method, True)
                    return execute(name, start, order[:8], saved=saved)

                yield dict(
                    name=name,
                    start=start,
                    method=method,
                    planning_ns=measure(lambda: plan(name, start, method)),
                    total_ns=measure(pipeline),
                    interval_total_ns=measure(
                        lambda: execute(name, start, plan(name, start, method)[:8], True)
                    ),
                    interval_ns=measure(lambda: execute(name, start, chosen, True)),
                    plain_ns=measure(lambda: execute(name, start, chosen)),
                )


def panel():
    return dict(
        controls=controls(),
        contests=[contest(k, s) for k, starts in STARTS.items() for s in starts],
    )
