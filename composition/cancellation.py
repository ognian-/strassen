"""Optimizing disjoint cores with bounded terminal cancellation and exact replay."""

from collections import Counter
from functools import lru_cache
from itertools import combinations

from .cycles import generators, graphs
from .gamma_geometry import GammaLaw
from .lift import support
from .optimize import checked_scheme
from .recovery import SHAPE, TARGET, sources
from .shared import Circuit, compile_stage
from .steering import _canonical, flips, ranking, scores


def orient(v):
    sign = next(x for x in v if x)
    return tuple(sign * x for x in v)


def trace(circuit, rows):
    """Integer wire forms, allowing cancellation also on a transposed circuit."""
    n = len(rows[0])
    values = [None] + [tuple(int(i == j) for j in range(n)) for i in range(n)]

    def read(ref):
        if type(ref) is not int or not 1 <= abs(ref) < len(values):
            raise ValueError("dangling wire")
        return values[ref] if ref > 0 else tuple(-x for x in values[-ref])

    for i, j in circuit.gates:
        values.append(tuple(a + b for a, b in zip(read(i), read(j))))
    if tuple(map(read, circuit.outputs)) != rows:
        raise ArithmeticError("incorrect cancelled interface")
    return values[1:]


@lru_cache(maxsize=4096)
def compile_rows(rows, cap=None):
    """Remove at most cap demands. Each is formed by cancelling one raw letter
    from a strictly larger retained demand. No terminal feeds another gate.
    """
    if cap is None:
        cap = len(rows)
    if cap < 0:
        raise ValueError("negative terminal budget")
    if not rows or any(
        len(v) != len(rows[0]) or not any(v) or not set(v) <= {-1, 0, 1} for v in rows
    ):
        raise ValueError("nonzero signed forms required")
    forms = sorted({orient(v) for v in rows})
    choices = {}
    for big in forms:
        for i, a in enumerate(big):
            if not a:
                continue
            sub = big[:i] + (0,) + big[i + 1 :]
            if sum(map(abs, sub)) >= 2 and orient(sub) in forms:
                choices.setdefault(orient(sub), []).append((big, -a * (i + 1)))
    best = None
    count = 0
    for size in range(min(cap, len(choices)) + 1):
        for deleted in combinations(sorted(choices), size):
            rules = {
                s: next((rule for rule in choices[s] if rule[0] not in deleted), None)
                for s in deleted
            }
            if not all(rules.values()):
                continue
            core = tuple(v for v in forms if v not in rules)
            circuit = compile_stage(core)
            count += 1
            if circuit.lower != len(circuit.gates):
                raise ArithmeticError("core not closed")
            if best and len(circuit.gates) + size >= best.lower:
                continue
            refs = dict(zip(core, circuit.outputs))
            gates = list(circuit.gates)
            for s, (big, literal) in rules.items():
                gates.append((refs[big], literal))
                sign = next(x * y for x, y in zip(s, big) if x)
                refs[s] = sign * (len(rows[0]) + len(gates))
            outputs = tuple(refs[orient(v)] * next(x for x in v if x) for v in rows)
            best = Circuit(len(gates), tuple(gates), outputs)
            trace(best, rows)
            chosen = deleted
    return best, chosen, count


def price(host):
    data = []
    for axis, rows in enumerate(zip(*host)):
        original = compile_stage(rows)
        best, removed, count = compile_rows(rows)
        if original.lower != len(original.gates):
            raise ArithmeticError("unclosed baseline")
        wires = trace(best, rows)
        if axis == 2:
            adjoint = best.transpose(len(rows[0]))
            trace(adjoint, tuple(zip(*rows)))
            if len(adjoint.gates) != len(best.gates) + len(rows) - len(rows[0]):
                raise ArithmeticError("incorrect reverse count")
        offset = len(rows) - len(rows[0]) if axis == 2 else 0
        data.append(
            dict(
                before=len(original.gates) + offset,
                after=len(best.gates) + offset,
                choices=count,
                terminals=removed,
                gates=best.gates,
                outputs=best.outputs,
                wires=wires,
            )
        )
    return data


def cones(wires):
    """One independent source per (input coordinate, distinct signed wire up to sign)."""
    return [{orient(v) for v in wires if v[i]} for i in range(len(wires[0]))]


def coupled(old, new, host, trial):
    """Compare two executions on the same input basis, separately per axis."""
    before, after = (graphs(SHAPE, tuple(map(support, h)), TARGET) for h in (host, trial))
    out = []
    for a, b in zip(old, new):
        left, right = cones(a["wires"]), cones(b["wires"])
        common = [len(x & y) for x, y in zip(left, right)]
        law = GammaLaw(list(map(len, left)), list(map(len, right)), common)
        observations = []
        for o, (g, h) in enumerate(zip(before, after)):
            cycles = [
                {(i, j): v for (i, j), v in z.items() if i < j and v} for z in generators(g | h)
            ]
            for i, j in combinations(range(len(cycles)), 2):
                z, w = cycles[i], cycles[j]
                angles = []
                for height in (2, 4, 8):
                    zz, ww, zw = (law.pair(u, v, height) for u, v in ((z, z), (w, w), (z, w)))
                    angles.append(zw**2 / (zz * ww) if zz * ww else None)
                observations.append(
                    dict(output=o, pair=(i, j), angles=angles, degrees=law.degree_terms(z, w))
                )
        out.append(dict(alpha=law.alpha, beta=law.beta, common=common, pairs=observations))
    return out


def features(host):
    """Input incidence of distinct requested forms. No circuit optimization."""
    result = scores(host)
    mass = 0
    for rows in zip(*host):
        counts = Counter(i for v in set(map(orient, rows)) for i, x in enumerate(v) if x)
        mass += sum(x * (x - 1) // 2 for x in counts.values())
    result["incidence"] = -mass
    return result


def next_layer(host):
    """Deduplicate complete endpoints up to slot order and gauge, as in IV-B."""

    def key(h):
        return tuple(sorted(map(_canonical, h)))

    first = list(flips(host))
    seen = {key(host)} | {key(t) for _, t in first}
    for _, trial in first:
        for _, h in flips(trial):
            label = key(h)
            if label not in seen:
                seen.add(label)
                yield h


def panel(cache=None):
    results = {}
    for name, scheme in sources(cache):
        host = tuple(g.factors for g in scheme.terms)
        old = price(host)
        base = tuple(sum(a[key] for a in old) for key in ("before", "after"))
        deltas, examples, records = Counter(), [], []
        geometry = Counter()
        for pair, trial in flips(host):
            observable = features(trial)
            checked_scheme(scheme, trial)
            new = price(trial)
            costs = tuple(sum(a[key] for a in new) for key in ("before", "after"))
            gain = base[1] - costs[1]
            examples.append((gain > 0, observable))
            deltas[str(costs[0] - costs[1])] += 1
            laws = coupled(old, new, host, trial)
            for law in laws:
                for observation in law["pairs"]:
                    values = observation["angles"]
                    if None in values:
                        geometry["degenerate"] += 1
                    elif len(set(values)) == 1:
                        geometry["stable"] += 1
                    else:
                        geometry["changed"] += 1
            if gain > 0 or costs[0] < base[0]:
                records.append(
                    dict(
                        slots=pair,
                        replacement=[trial[i] for i in pair],
                        stages=new,
                        costs=costs,
                        law=laws,
                    )
                )
        results[name] = dict(
            costs=base,
            stages=old,
            winners=records,
            discounts=deltas,
            geometry=geometry,
            ranking=ranking(examples),
        )
        if len(host) == 23:
            second = []
            histogram = Counter()
            for trial in next_layer(host):
                observable = features(trial)
                checked_scheme(scheme, trial)
                stages = price(trial)
                cost = sum(a["after"] for a in stages)
                second.append((cost < base[1], observable))
                histogram[base[1] - cost] += 1
            results[name]["second"] = dict(savings=histogram, ranking=ranking(second))
    return results


def execute(stages, left, right):
    """Run a saved three-stage 3x3 compiler record on two row-major inputs."""
    if len(left) != 9 or len(right) != 9 or len(stages) != 3:
        raise ValueError("two flattened 3x3 inputs and three stages required")

    def apply(stage, data, reverse=False):
        gates = tuple(map(tuple, stage["gates"]))
        c = Circuit(len(gates), gates, tuple(stage["outputs"]))
        if reverse:
            c = c.transpose(9)
        if len(c.gates) != stage["after"]:
            raise ValueError("stage has wrong addition count")
        values = [None, *data]

        def read(ref):
            if type(ref) is not int or not 1 <= abs(ref) < len(values):
                raise ValueError("dangling input")
            return values[ref] if ref > 0 else -values[-ref]

        for x, y in c.gates:
            values.append(read(x) + read(y))
        return tuple(read(i) for i in c.outputs)

    a, b = apply(stages[0], left), apply(stages[1], right)
    return apply(stages[2], [x * y for x, y in zip(a, b, strict=True)], True)
