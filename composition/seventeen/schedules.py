"""Parity trades on signed Jones residuals and acquisition costs on fresh tuples."""

import json
from collections import Counter, defaultdict
from hashlib import sha256
from math import factorial
from random import Random
from string import ascii_lowercase
from time import perf_counter
from .. import schedule_pilot as p
from ..six import transfer as t
from ..eight import execution as e
from ..eleven.execution import population
from ..geometry import indices
from ..ownership import unions

TOGGLES = (8, 1, 2, 3, 12, 13, 14, 7, 9, 10, 6, 4)
EDITS = {1: "w", 2: "g", 3: "f", 12: "b", 13: "s", 14: "t"}
MODES = ("unit", "nodes", "width", "calibrated")


def trade(labels, flip, ratio=8):
    def row(mask, j):
        q = list(p.point(int(4 in mask), int(8 in mask), j))
        env = dict(zip(ascii_lowercase, q))
        if j == 11:
            step = 6 * env["a"] - 10
            if 9 in mask:
                env.update(m=env["m"] + step, b=1, t=3)
            if 10 in mask:
                env["i"] = 1
            if 6 in mask:
                env.update(x=env["x"] + 8 * env["a"] - 17, s=2)
            if 7 in mask:
                env["u"] = 0
        elif j == 5:
            if 6 in mask:
                # A=2, x=1 makes Q6 fail. For u=3 the large coefficient in Q11 is
                # 65, with 1+3c=8449 and n+4dy=130 from the second Pell power.
                ell = 4 if 10 in mask else 1
                m = 7 if ell == 4 else 2
                env.update(
                    a=2,
                    l=ell,
                    m=m,
                    p=3,
                    b=(m + ell - 3) // 2,
                    y=8,
                    h=0,
                    j=17,
                    w=0,
                    z=17,
                    q=17,
                    t=(3 * m + 3 * ell - 17) // 2,
                )
                if ell == 1:
                    env.update(h=1, j=7, w=1, z=9, t=0)
                if 9 in mask:
                    env.update(m=m + 2, b=env["b"] + 1, t=env["t"] + 3)
                if 7 in mask:
                    env.update(u=3, c=2816, d=4)
            else:
                if 9 in mask or 10 in mask:
                    ell = 1 + int(10 in mask)
                    m = 1 + int(9 in mask)
                    P = 2 * ell + m
                    y = m + ell * (P - 1) - 1
                    z = P * (y + 1)
                    Q = 1 + P * y
                    env.update(l=ell, m=m, p=P, y=y, z=z, q=Q, h=z - Q, j=2 * Q - z, w=0)
                if 7 in mask:
                    env["u"] = 0
            env.update(
                e=4 + env["p"] + env["q"] + env["z"] + int(4 in mask),
                v=env["y"] - 2 - env["l"] + int(8 in mask),
            )
        q = [env[k] for k in ascii_lowercase]
        if min(q) < 0:
            raise ArithmeticError("negative coordinate")
        for i, k in EDITS.items():
            if i in mask:
                q[ascii_lowercase.index(k)] += 1
        if {i for i, v in enumerate(p.constraints(q), 1) if v} != mask | ({j} if j else set()):
            raise ArithmeticError("trade", mask, j, p.constraints(q), q)
        return tuple(q)

    result = Counter()
    for m in range(1 << len(labels)):
        result[row({labels[i] for i in indices(m)}, 11 if (m.bit_count() + flip) % 2 else 5)] += 1
    # Common multiplicities force a useful prefix, without expanding repeated tuples.
    for i, k in enumerate(labels):
        for j in [0] if k == 4 else [5, 11]:
            result[row({k}, j)] += ratio ** (len(labels) - i)
    return result


def grouped(work):
    groups = defaultdict(list)
    for j in indices(p.union_all(work)):
        groups[sum((w >> j & 1) << i for i, w in enumerate(work))].append(j)
    return groups


def failures(masks, n):
    return [sum((m >> i & 1) << j for j, m in enumerate(masks)) for i in range(n)]


def record(g, roots, rows):
    # Reconstruct the reference trace without storing repeated large integers.
    h = sha256()
    out = []
    peak = 0
    for q in rows:
        v = g.run(dict(zip(ascii_lowercase, q)))
        residuals = tuple(v[r] for r in roots)
        widths = [abs(x).bit_length() for x in v]
        peak = max(peak, max(widths))
        h.update(json.dumps([q, residuals, widths]).encode())
        out.append(sum(bool(x) << i for i, x in enumerate(residuals)))
    return dict(digest=h.hexdigest(), masks=out, peak=peak)


def exact(m, prices):
    # Each vector has one charge per legal prefix. Count all minimizers.
    dp = [(0, (), 1)]
    for s in range(1, 1 << m):
        best = None
        count = 0
        for j in indices(s):
            a = s ^ (1 << j)
            c, path, n = dp[a]
            c += prices[j][a]
            if best is None or c < best[0]:
                best = c, path + (j,)
                count = n
            elif c == best[0]:
                count += n
                best = min(best, (c, path + (j,)))
        dp.append((*best, count))
    return dp[-1]


def transitions(m, tables):
    out = [[0] * (1 << m) for _ in range(m)]
    for mask, items in tables.items():
        for j in indices(mask):
            a = out[j]
            for s, x in items:
                a[s] += x
    return out


def price_family(g, roots, cal, labels, sets):
    active = labels + (5, 11)
    m = len(active)
    rows = sorted(set(sets[0]) | set(sets[1]))
    masks, work, width = t.compile_batch(g, roots, rows)
    costs, _ = e.charge(g, [dict(zip(ascii_lowercase, q)) for q in rows], cal)
    masks = [masks[k - 1] for k in active]
    work = [work[k - 1] for k in active]
    groups = grouped(work)
    f = failures(masks, len(rows))
    answer = dict(active=active, reference=record(g, roots, rows))
    hist = []
    for batch in sets:
        v = [0] * (1 << m)
        for q, j in zip(rows, f):
            v[j] += batch[q]
        hist.append(v)
    if any(v[0] for v in hist):
        raise ArithmeticError("pass")
    orders = {}
    for mode in MODES:
        best = []
        first = None
        both = sets[0] + sets[1]
        for batch in [*sets, both]:
            table = {}
            for u, items in groups.items():
                if mode == "unit" and u.bit_count() > 1:
                    continue
                h = [0] * (1 << m)
                for q, k, x, y in zip(rows, f, width, costs):
                    value = (
                        1
                        if mode == "unit"
                        else len(items)
                        if mode == "nodes"
                        else sum((x if mode == "width" else y)[j] for j in items)
                    )
                    h[k] += value * batch[q]
                table[u] = [(s, v) for s, v in enumerate(reversed(e.zeta(h))) if not s & u]
            prices = transitions(m, table)
            cost, order, count = exact(m, prices)
            if first is None:
                first = prices
            elif batch is sets[1]:
                # On disjoint prefix sets use the restricted intersection moments.
                depth = min(
                    (
                        s.bit_count()
                        for j in range(m)
                        for s in range(1 << m)
                        if first[j][s] != prices[j][s]
                    ),
                    default=None,
                )
            a = check = 0
            prefix = []
            for j in order:
                if prices[j][a]:
                    prefix.append(active[j])
                check += prices[j][a]
                a |= 1 << j
            if check != cost:
                raise ArithmeticError("plan")
            best.append(dict(cost=cost, prefix=prefix, ties=count))
        orders[mode] = dict(
            plans=best,
            excess=best[2]["cost"] - sum(v["cost"] for v in best[:2]),
            transition_degree=depth,
        )
    at = (1 << (m - 1)) - 1
    counts = [e.zeta(v[::-1])[::-1] for v in hist]
    spectra = [e.walsh(v) for v in hist]
    weights = [
        [sum(x for i, x in enumerate(v) if i.bit_count() == k) for k in range(m + 1)] for v in hist
    ]
    differing = [i for i in range(1 << m) if counts[0][i] != counts[1][i]]
    if weights[0] != weights[1] or differing != [at, at ^ (3 << (m - 2))]:
        raise ArithmeticError("moments")
    if min(i.bit_count() for i in range(1 << m) if spectra[0][i] != spectra[1][i]) != m - 1:
        raise ArithmeticError("spectrum")

    def marked(v):
        # Ordered marked Pascal product by a square-free recurrence.
        coeff = [0] * (at + 1)
        for f0, n in enumerate(v):
            if not n:
                continue
            a = {0: 1}
            for i in indices(f0 & at):
                for v0 in list(a):
                    s = v0 | (1 << i)
                    a[s] = sum(a[s ^ (1 << j)] for j in indices(s))
            for s, x in a.items():
                coeff[s] += n * x
        return coeff

    for v, w in zip(hist, counts):
        if marked(v) != [factorial(i.bit_count()) * w[i] for i in range(at + 1)]:
            raise ArithmeticError("marked")
    answer.update(
        weights=weights[0],
        degree=m - 1,
        orders=orders,
        measurements=[[w[at], v[at], factorial(m - 1) * w[at]] for w, v in zip(counts, spectra)],
        multiplicities=[[batch[q] for q in rows] for batch in sets],
    )
    return answer


def calibration():
    return json.loads((p.ARCHIVE / "campaign9/calibration.json").read_text())


def perturb(rng):
    rows = []
    for _ in range(48):
        q = list(p.point(rng.randrange(2), rng.randrange(2), rng.choice((5, 11))))
        for key in rng.sample(list("wgfbst"), rng.randrange(4)):
            q[ascii_lowercase.index(key)] += rng.getrandbits(24) + 1
        rows.append(tuple(q))
    return rows


def benchmark(g, roots, cal, rows, times, fitted):
    def measure(name, f):
        t0 = perf_counter()
        v = f()
        times[name] = perf_counter() - t0
        return v

    masks, work, width = measure("acquire", lambda: t.compile_batch(g, roots, rows))
    envs = [dict(zip(ascii_lowercase, q)) for q in rows]
    costs, _ = measure("calibrate", lambda: e.charge(g, envs, cal))
    m = len(masks)
    n = len(rows)
    owners = grouped(work)
    f = failures(masks, n)
    rejected = unions(masks)
    ref = record(g, roots, rows)
    if f != ref["masks"]:
        raise ArithmeticError("mask")
    report = dict(reference=ref, patterns=len(set(f)))
    for mode in MODES:
        batch = (masks, work, costs if mode == "calibrated" else width)
        price_mode = mode if mode in MODES[:2] else "width"
        best = measure(mode + "_dp", lambda: t.optimize(batch, price_mode))
        greedy = measure(mode + "_greedy", lambda: t.optimize(batch, price_mode, True))

        def replay(order):
            stats = [t.lazy(g, roots, q, order) for q in rows]
            return [sum(x) for x in zip(*stats)]

        a = measure(mode + "_replay", lambda: replay(best["order"]))
        b = measure(mode + "_greedy_replay", lambda: replay(greedy["order"]))
        if mode != "calibrated":
            for d, stats in [(best, a), (greedy, b)]:
                if d["cost"] != stats[MODES.index(mode) + 1]:
                    raise ArithmeticError("replay")
        elif any(e.price_order(batch, r["order"]) != r["cost"] for r in (best, greedy)):
            raise ArithmeticError("charge")
        report[mode] = dict(exact=best, greedy=greedy, live=a, greedy_live=b)
        if mode == "calibrated":
            report[mode]["fitted"] = e.price_order(batch, fitted)
            if report[mode]["fitted"] < best["cost"]:
                raise ArithmeticError("fit")
        if mode not in MODES[2:]:
            continue
        timer = {}
        times[mode] = timer

        def step(name, f):
            t0 = perf_counter()
            v = f()
            timer[name] = perf_counter() - t0
            return v

        totals = step(
            "aggregate",
            lambda: {
                u: [sum(v[i] for i in items) for v in batch[2]] for u, items in owners.items()
            },
        )

        def build(method):
            sums = {}
            cells = reads = 0
            for u, weights in totals.items():
                ids = list(indices(((1 << m) - 1) ^ u))
                allowed = unions([1 << j for j in ids])
                if method == "explicit":
                    sums[u] = [
                        (s, sum(w for i, w in enumerate(weights) if not rejected[s] >> i & 1))
                        for s in allowed
                    ]
                    cells += n
                    reads += n * len(allowed)
                elif method == "sparse":
                    h = Counter()
                    for k, w in zip(f, weights):
                        h[k] += w
                    sums[u] = [(s, sum(w for k, w in h.items() if not s & k)) for s in allowed]
                    cells += 2 * len(h)
                    reads += len(h) * len(allowed)
                elif method == "projected":
                    h = [0] * len(allowed)
                    for k, w in zip(f, weights):
                        h[sum(((k >> i) & 1) << j for j, i in enumerate(ids))] += w
                    sums[u] = list(zip(allowed, reversed(e.zeta(h))))
                    cells += len(h)
                    reads += n * len(ids)
                else:
                    h = [0] * (1 << m)
                    for k, w in zip(f, weights):
                        h[k] += w
                    vals = e.survivor(h) if method == "walsh" else e.zeta(h)[::-1]
                    sums[u] = [(s, vals[s]) for s in allowed]
                    cells += len(h)
                    reads += n
            return sums, [cells, reads]

        reference = None
        storage = {}
        for method in ["projected", "sparse", "explicit", "full", "walsh"]:
            sums, ledger = step(method, lambda: build(method))
            storage[method] = ledger
            if reference is None:
                reference = sums
            elif sums != reference:
                raise ArithmeticError("legal prefixes")
        prices = step("expand", lambda: transitions(m, reference))
        optimum = step("plan", lambda: exact(m, prices))
        if optimum[:2] != (best["cost"], best["order"]):
            raise ArithmeticError("tie")

        def lookup():
            return sum(
                prices[j][sum(1 << k for k in best["order"][:i])]
                for i, j in enumerate(best["order"])
            )

        if step("lookup", lookup) != best["cost"]:
            raise ArithmeticError("lookup")
        report[mode].update(
            ties=optimum[-1],
            storage=storage,
            entries=sum(map(len, reference.values())),
            reads=sum(u.bit_count() * len(z) for u, z in reference.items()),
            saved=greedy["cost"] - best["cost"],
        )
        # IX table in ns. Estimate reuses against the calibrated greedy order.
        if mode == "calibrated":
            saved = greedy["cost"] - best["cost"]
            overhead = (
                timer["aggregate"]
                + timer["projected"]
                + timer["expand"]
                + timer["plan"]
                - times[mode + "_greedy"]
            )
            timer["reuses"] = None if not saved else max(1, -int(-overhead * 1e9 // saved))
    return report


def fresh_batch(i, name):
    rng = Random(17190 + i)
    return (
        perturb(rng)
        if i >= 4
        else [population(rng, name, rng.choice([4, 32, 128])) for _ in range(48)]
    )


def run(times, inputs):
    g, roots, _ = p.graph()
    cal = calibration()
    families = []
    t0 = perf_counter()
    for n in range(1, len(TOGGLES) + 1):
        labels = TOGGLES[:n] if n < 8 else (*TOGGLES[: n - 1], 4)
        r = price_family(g, roots, cal, labels, [trade(labels, j) for j in range(2)])
        families.append(r)
    times["matched"] = perf_counter() - t0
    fresh = {}
    t0 = perf_counter()
    train = sum(p.populations(), [])
    masks, work, _ = t.compile_batch(g, roots, train)
    costs, _ = e.charge(g, [dict(zip(ascii_lowercase, q)) for q in train], cal)
    fit = t.optimize((masks, work, costs), "width")
    times["fit"] = perf_counter() - t0
    for i, name in enumerate(("box", "late", "shift", "mixed", *(f"perturb{j}" for j in range(5)))):
        rows = fresh_batch(i, name)
        times[name] = {}
        fresh[name] = benchmark(g, roots, cal, rows, times[name], fit["order"])
    return dict(
        fit=fit, matched=families, fresh=fresh, owners=grouped(t.compile_batch(g, roots, [])[1])
    )
