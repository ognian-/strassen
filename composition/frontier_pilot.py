"""Finite tests for the Campaign XXII assessment, using archived inputs only."""

import json
from collections import defaultdict
from fractions import Fraction
from functools import cache, reduce
from itertools import product
from operator import or_

from .campaign9 import ARCHIVE as IX
from .campaign21 import ARCHIVE as XXI
from .eleven.digits import components
from .fold_pilot import profile
from .ten.digits import extract
from .twentyone.union import ARCHIVE as XV
from .twentyone.union import basis, indices, u
from .twentyone.wires import partition, w


def routes(graph, sources):
    """Retain a route exactly when it belongs to at least one retained square."""
    for z, faces in graph.items():
        edges = [e for e, support in faces.items() if not sources.isdisjoint(support)]
        reps = components(edges, {a for e in edges for a in e})
        for x in reps[1:]:
            yield x, z, reps[0]


def acquisition(loops):
    """Return an exact table builder for one fixed loop basis, at depths 2 and 3."""

    @cache
    def state(axes):
        if not axes:
            return u.reduce_flags([]), ([], [], []), (0, 0)
        prev, separate, _ = state(axes[:-1])
        joint = u.reduce_flags(rows(axes[-1]), prev)
        flags = u.flags(joint)
        if len(axes) == 1:
            return joint, flags, (0, 0)
        merged = [basis(a + b) for a, b in zip(separate, state(axes[-1:])[1], strict=True)]
        return (
            joint,
            merged,
            tuple(
                (1 << (len(loops) - len(merged[d]))) - (1 << (len(loops) - len(flags[d])))
                for d in (1, 2)
            ),
        )

    @cache
    def rows(base):
        return u.observe(loops, base)

    def tables(axes):
        gaps = [state(tuple(axes[j] for j in indices(m)))[2] for m in range(1 << len(axes))]
        return [u.zeta(u.coefficients(v)) for v in zip(*gaps)]

    return tables


def walsh(values):
    a = list(values)
    bit = 1
    while bit < len(a):
        for j in range(len(a)):
            if j & bit:
                x, y = a[j ^ bit], a[j]
                a[j ^ bit], a[j] = x + y, x - y
        bit *= 2
    return a


def supersets(values):
    return u.zeta(values[::-1])[::-1]


def edge_counts(values):
    """Number of futures distinguishing each m from m with a single bit added."""
    result = []
    for i in range(len(values).bit_length() - 1):
        bit = 1 << i
        diff = [int(x != values[j | bit]) for j, x in enumerate(values)]
        result.append([v << m.bit_count() for m, v in enumerate(supersets(diff))])
    return result


def analyse(tables):
    """Compare support of Walsh modes, Boolean inversion and simultaneous rank."""
    values = list(zip(*tables, strict=True))
    keys = [reduce(or_, k) for k in zip(*(profile(t) for t in tables), strict=True)]
    counts = edge_counts(values)
    sums = [supersets(t) for t in tables]
    order = 0
    misses = []
    for m, key in enumerate(keys):
        active = sum(1 << i for i, c in enumerate(counts) if c[m])
        if key != active:
            raise ArithmeticError("rank disagrees with continuation")
        if not active:
            continue
        singles = sum(1 << i for i in indices(key) if any(s[m] != 2 * s[m | 1 << i] for s in sums))
        order = max(order, 1)
        if singles != key:
            misses.append(m)
            spectra = [walsh([t[m | j] for j in range(len(values))]) for t in tables]
            nonzero = [j for j, vals in enumerate(zip(*spectra)) if any(vals)]
            for i in indices(key ^ singles):
                order = max(order, min(j.bit_count() for j in nonzero if j >> i & 1))
    delta = min((v for c in counts for v in c if v), default=None)
    return [len(set(keys)), order, delta, misses]


def collisions(table):
    """Compare two candidate observations to the complete continuation on six axes."""
    seen = [{}, {}]
    fail = [False, False]
    for m, key in enumerate(profile(table)):
        spectrum = walsh([table[m | s] for s in range(64)])
        signed = tuple(v for j, v in enumerate(spectrum) if j.bit_count() <= 1)
        power = [0] * 7
        for j, v in enumerate(spectrum):
            power[j.bit_count()] += v * v
        for i, k in enumerate([signed, tuple(power)]):
            if seen[i].setdefault((table[m], k), key) != key:
                fail[i] = True
    return fail


def changed_sources():
    graphs = extract(json.loads((IX / "geometry.json").read_text())["full"])
    records = []
    for centre, graph in sorted(graphs.items()):
        for source in range(64):
            keep = {u.BASES[i] for i in indices(source)}
            loops = [(centre, *r, centre) for r in routes(graph, keep)]
            data = acquisition(loops)(u.BASES)
            results = [analyse([t]) for t in data]
            for record, t in zip(results, data):
                record.extend(collisions(t) if record[1] else [False, False])
            records.append([centre, source, len(loops), *results])
            if centre == 1282529 and keep == {10, 16}:
                spectra = [walsh([data[0][m | s] for s in range(64)]) for m in (9, 17)]
                witness = dict(loops=loops, table=data[0], spectra=spectra)
    return dict(
        faces=sum(len(f) for g in graphs.values() for f in g.values()),
        records=records,
        witness=witness,
    )


def fixed_sources():
    jobs = defaultdict(list)
    for i, r in enumerate(json.loads((XV / "union.json").read_text())["panels"]):
        jobs[r["centre"]].append((i, r))
    expected = json.loads((XXI / "union.json").read_text())["records"]
    records = []
    for chart in u.charts():
        clients = jobs[chart["centre"]]
        if not clients:
            continue
        fresh = max(max(r["extra"]) for _, r in clients) + 1
        tables = acquisition(chart["loops"])
        for i, r in clients:
            a, b = r["extra"]
            menu = [t for k in (b, fresh, fresh + 1, fresh + 2) for t in tables((*u.BASES, a, k))]
            first = menu[r["level"] - 2]
            initial = [
                0 if m & r["neutral"] else sum(x for h, x in r["terms"] if h & m == h)
                for m in range(256)
            ]
            if first != initial:
                raise ArithmeticError("XV error table")
            one, all_eight = analyse([first]), analyse(menu)
            if [one[0], all_eight[0]] != [expected[i][3], expected[i][6]]:
                raise ArithmeticError("XXI class count")
            records.append([i, one, all_eight])
    return sorted(records)


def proof_states(record):
    """Deletion closure and observational refinements for archived RDIC proofs."""
    proofs = [frozenset(map(tuple, p["rows"])) for p in record["proofs"]]
    addresses = sorted(set.union(*(set(s) for s in proofs)))
    start = {frozenset(ids): n for ids, n in record["types"]}
    avoid = [frozenset(i for i, p in enumerate(proofs) if a not in p) for a in addresses]
    states = list(start)
    ids = {s: i for i, s in enumerate(states)}
    transitions = []
    for s in states:
        row = []
        for keep in avoid:
            t = s & keep
            if t not in ids:
                ids[t] = len(states)
                states.append(t)
            row.append(ids[t])
        transitions.append(row)
    colours = list(map(bool, states))
    sizes = []
    while True:
        sizes.append(len(set(colours[: len(start)])))
        names = {}
        refined = []
        for c, row in zip(colours, transitions, strict=True):
            signature = c, tuple(colours[i] for i in row)
            refined.append(names.setdefault(signature, len(names)))
        if len(names) == len(set(colours)):
            break
        colours = refined
    if len(names) != len(states):
        raise ArithmeticError("indistinguishable proof families")
    losses = [sum(n for s, n in start.items() if not s & keep) for keep in avoid]
    return dict(
        states=len(states),
        initial=sizes,
        losses=sum(losses),
        per_address=[[a, k] for a, k in zip(addresses, losses) if k],
    )


def clock(example):
    """Rebuild hard tails and compare three geometric clocks and a mixture."""
    n = len(example["params"])
    data = w.layer_data([(*q, 1) for q in example["params"]])
    free = len(example["cells"]).bit_length() - 1
    cells = {sum(v << i for i, v in enumerate(k[-free:])): p for k, p in data.items()}
    demands = [sum(cells[i]) for i in range(len(cells))]
    if [[d, sum(cells[i][: n + 1])] for i, d in enumerate(demands)] != example["cells"]:
        raise ArithmeticError("hard allowance")
    ideals = [r[0] for r in example["ideals"]]
    full = list(range(len(cells)))

    def winners(tails):
        cap = [sum(x * tails[j] for j, x in enumerate(cells[i])) for i in full]
        ratios = [Fraction(sum(demands[i] for i in I), sum(cap[i] for i in I)) for I in ideals]
        return [I for r, I in zip(ratios, ideals) if r == max(ratios)]

    q = [Fraction(1, 4), Fraction(1, 2), Fraction(3, 4)]
    tails = [[t**j for j in range(2 * n + 1)] for t in q]
    mixture = [sum(v) / 3 for v in zip(*tails)]
    if not all(winners(t) == [full] for t in [*tails, mixture]):
        raise ArithmeticError("geometric clock")
    return dict(hard=[r[0] for r in example["ideals"] if r[2] > 2], geometric=full)


def addressed_block():
    """Enumerate all modulo-four lifts, projecting away only unused coordinates."""
    loops = next(c["loops"] for c in u.charts() if c["centre"] == 3070663)
    addresses = [(2, 15), (5, 7), (10, 4), (3, 9)]
    rows = [u.observe(loops, b)[i] for b, i in addresses]
    active = [j for j, col in enumerate(zip(*rows)) if any(col)]
    projected = [[r[i] for i in active] for r in rows]
    valid = [set() for _ in range(16)]
    for v in product(range(4), repeat=len(active)):
        zero = sum(
            1 << j for j, r in enumerate(projected) if sum(a * b for a, b in zip(r, v)) % 4 == 0
        )
        for mask in range(16):
            if mask & zero == mask:
                valid[mask].add(tuple(x % 2 for x in v))
    separate = [
        len(set.intersection(valid[0], *(valid[1 << i] for i in indices(m)))) for m in range(16)
    ]
    common = list(map(len, valid))
    return dict(
        addresses=addresses,
        width=len(loops),
        coordinates=active,
        rows=projected,
        alternating=[u.zeta(u.coefficients(v))[7::8] for v in [separate, common]],
    )


def exponential(x, degree=40):
    """Enclose exp(-x) by consecutive Taylor polynomials at zero."""
    s = t = Fraction(1)
    for k in range(1, degree + 1):
        t *= -x / k
        s += t
    return sorted([s, s - t])


def laplace(j):
    """Rational enclosure for XI's L_1(28.381 j), see assessment for error proof."""
    if not j:
        return Fraction(1), Fraction(1)
    a = Fraction(3 * 28381 * j, 4000)  # square of the frequency parameter
    scale = 10**18
    step = Fraction(1, 100)
    low, high = exponential(step, 10)
    down, up = int(scale * low), int(scale * high) + 1
    lo = hi = scale
    total_lo = total_hi = scale  # the integrand at 0 is 1
    for i in range(1, 2001):
        lo = lo * down // scale
        hi = hi * up // scale + 1
        x = i * step
        weight = 1 if i == 2000 else (4 if i % 2 else 2)
        factor = a / (x * (x * x + a))
        total_lo += weight * int((scale - hi) * factor)
        total_hi += weight * (int((scale - lo) * factor) + 1)
    # Integrate the rational factor alone in the tail. Log series at a/400 < 1.
    z = a / 400
    tail = sum((-1) ** (k + 1) * z**k / k for k in range(1, 17)) / 2
    error = Fraction(1, 10**7)
    lower = total_lo * step / (3 * scale) - error + (1 - Fraction(hi, scale)) * tail
    upper = total_hi * step / (3 * scale) + error + tail + z**17 / 34
    return exponential(upper)[0], exponential(lower)[1]


def shared_clock(menu):
    shape = next(h for t, h in menu if t == [28, 24, 1])
    if w.profile(partition(shape)) != (28, 24, 1):
        raise ArithmeticError("direction type")
    terms = [laplace(i) for i in range(5)]
    # Outward rounding keeps the arithmetic on the capacity polynomials small.
    unit = 10**9
    limits = [[int(a * unit), int(b * unit) + 1] for a, b in terms]
    limits[0] = [unit, unit]
    f, full = [1, 23, 4], [1, 24, 4]
    origin, arm = w.multiply(f, f), w.multiply(f, full)
    union = [2 * x - y for x, y in zip(arm, origin, strict=True)]
    polys = [origin, arm, w.multiply(full, full), union]
    intervals = []
    for p in polys:
        low, high = (sum(x * y for x, y in zip(p, v)) for v in zip(*limits))
        num = sum(p) * unit * 10**6
        intervals.append([num // high, num // low + 1])
    return dict(shape=shape, moments_nano=limits, ratios_micro=intervals)


def large_chart():
    """Targeted full-chart test. Recompute all subsets before taking the spectra."""
    loops = next(c["loops"] for c in u.charts() if c["centre"] == 1282529)
    bases = [
        898,
        7047,
        904,
        922,
        1037,
        7282,
        1291,
        1071,
        1038,
        19419,
        1288,
        1068,
        1124,
        7215,
        1127,
        1136,
    ]
    rows = []
    for b in bases:
        (row,) = u.observe(loops, b)
        rows.append(row)
    triples = []
    for i in range(0, len(bases), 4):
        a, b, c, d = rows[i : i + 4]
        if any((w - x - 2 * y) % 4 or (z - x - y) % 2 for x, y, z, w in zip(a, b, c, d)):
            raise ArithmeticError("block relations")
        triples.extend([a, b, [(z - x - y) // 2 for x, y, z in zip(a, b, c)]])
    if len(basis([u.parity(r) for r in triples])) != len(triples):
        raise ArithmeticError("dependent blocks")

    def gap(mask):
        selected = [rows[i] for i in indices(mask)]
        individual = len(basis([u.parity(r) for r in selected]))
        common = len(u.flags(u.reduce_flags(selected, depth=2))[-1])
        return (1 << (len(loops) - individual)) - (1 << (len(loops) - common))

    size = 1 << len(bases)
    values = u.zeta(u.coefficients([gap(m) for m in range(size)]))
    samples = []
    for m in (0x777F, 0x77F7):
        a = walsh([values[m | j] for j in range(size)])
        samples.append([m, values[m], values[m | 8], [(i, v) for i, v in enumerate(a) if v]])
    return dict(bases=bases, width=len(loops), rank=len(triples), samples=samples)


def run():
    rdic = json.loads((XXI / "rdic.json").read_text())
    wires = json.loads((XXI / "wires.json").read_text())
    return dict(
        large=large_chart(),
        block=addressed_block(),
        clock=shared_clock(wires["menu"]),
        changed=changed_sources(),
        fixed=fixed_sources(),
        rdic=[proof_states(r) for r in rdic["records"]],
        directions={k: clock(wires[k]) for k in ("pair", "triple")},
    )


def render(data):
    # One row per client or source configuration to make reruns comparable.
    output = json.dumps(data, sort_keys=True)
    for rows in [data["changed"]["records"], data["fixed"]]:
        output = output.replace(json.dumps(rows), "[\n" + ",\n".join(map(json.dumps, rows)) + "\n]")
    return output + "\n"


if __name__ == "__main__":
    print(render(run()), end="")
