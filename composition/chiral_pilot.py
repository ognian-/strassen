"""Finite tests of the level-zero current coefficients in campaign19_plan.md.

Run python -B -m composition.chiral_pilot from the repository root.
"""

import json
from array import array
from collections import Counter
from itertools import combinations
from math import comb
from pathlib import Path

from .campaign6 import report_json
from .eighteen.comparisons import sparse, unpack
from .parsimony import clades
from .seven.geometry import cycles, planar, rotations
from .seventeen import schedules as j

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts"


def matrix(f, u, i):
    """One block for test i on a charge with failure mask f and owner mask u."""
    return int(not ((f | u) >> i & 1)), u >> i & 1, 1


def multiply(a, b):
    """Upper triangular matrices in (11, 12, 22) order."""
    p, q, r = a
    s, t, u = b
    return p * s, p * t + q * u, r * u


def bracket(a, b):
    return tuple(x - y for x, y in zip(multiply(a, b), multiply(b, a), strict=True))


def projected_residue(records, first, second, present=0, absent=0):
    """Keep blocks containing all present labels and missing every absent label."""
    total = 0
    for f, u, cost in records:
        r = bracket(matrix(f, u, first), matrix(f, u, second))
        for k in j.indices(present):
            r = bracket(r, matrix(f, u, k))
        for k in j.indices(absent):
            x, y, _ = matrix(f, u, k)
            r = bracket(r, (-x, -y, 0))  # E22 - L_k
        total += cost * r[1]
    return total


def evaluate(tree, matrices, op=bracket):
    if isinstance(tree, int):
        return matrices[tree]
    a, b = tree
    return op(evaluate(a, matrices, op), evaluate(b, matrices, op))


def comb_pair(tree):
    """Return the index of the first of two innermost leaves, or None."""
    a, b = tree
    if isinstance(a, int):
        return a if isinstance(b, int) else comb_pair(b)
    return comb_pair(a) if isinstance(b, int) else None


def intervals(tree):
    """Return all nonleaf half-open intervals including the root interval."""
    if isinstance(tree, int):
        return set()
    a, b = tree
    return intervals(a) | intervals(b) | {(leftmost(a), right_end(b))}


def leftmost(t):
    while isinstance(t, tuple):
        t = t[0]
    return t


def right_end(t):
    while isinstance(t, tuple):
        t = t[1]
    return t + 1


def graft(tree, slot, insert, width):
    if isinstance(tree, tuple):
        return tuple(graft(t, slot, insert, width) for t in tree)
    if tree == slot:
        return insert
    return tree if tree < slot else tree + width - 1


def geometry(d):
    trees = planar(0, d)
    ids = {t: i for i, t in enumerate(trees)}
    arcs = [intervals(t) - {(0, d)} for t in trees]
    adj = [{ids[u] for u in rotations(t)} for t in trees]
    if len(set(map(frozenset, arcs))) != len(trees):
        raise ArithmeticError("triangulation collision")
    for i, a in enumerate(arcs):
        if len(a) != d - 2 or {k for k, b in enumerate(arcs) if len(a ^ b) == 2} != adj[i]:
            raise ArithmeticError("flip incidence")

    # A single all-present sector distinguishes every formal signed adjacent pair.
    matrices = [(0, 1 << i, 1) for i in range(d)]
    labels = [comb_pair(t) for t in trees]
    counts = [labels.count(i) for i in range(d - 1)]
    if counts != [comb(d - 2, i) for i in range(d - 1)]:
        raise ArithmeticError("comb count")
    for t, i in zip(trees, labels, strict=True):
        expected = 0 if i is None else (-1) ** (i + 1) * (1 << i)
        if (
            evaluate(t, matrices) != (0, expected, 0)
            or evaluate(t, matrices, multiply) != matrices[0]
        ):
            raise ArithmeticError("bracketing")
    edges = [(i, k) for i, row in enumerate(adj) for k in row if k > i]
    faces = Counter(len(path) for path in cycles(adj))
    # The endpoint rotations in the eight-leaf Walsh distance control of VII.
    endpoint = (
        [(ids[(0, (mid, d - 1))], ids[((0, mid), d - 1)]) for mid in planar(1, d - 1)]
        if d >= 4
        else []
    )
    if any(k not in adj[i] or labels[i] != labels[k] for i, k in endpoint):
        raise ArithmeticError("endpoint rotation")

    chart_count = graft_count = active = 0
    for width in range(2, d):
        outer = d - width + 1
        for slot in range(outer):
            chart_count += 1
            chart = {i for i, a in enumerate(arcs) if (slot, slot + width) in a}
            image = set()
            for a in planar(0, outer):
                for b in planar(slot, slot + width):
                    i = ids[graft(a, slot, b, width)]
                    image.add(i)
                    graft_count += 1
                    nbr = {ids[graft(u, slot, b, width)] for u in rotations(a)}
                    nbr.update(ids[graft(a, slot, v, width)] for v in rotations(b))
                    if adj[i] & chart != nbr:
                        raise ArithmeticError("induced product")
                    p, q = comb_pair(a), comb_pair(b)
                    expected = q if p is not None and slot in (p, p + 1) else None
                    if labels[i] != expected:
                        raise ArithmeticError("graft criterion")
                    active += expected is not None
            if image != chart:
                raise ArithmeticError("diagonal facet")
    return dict(
        leaves=d,
        trees=len(trees),
        edges=len(edges),
        squares=faces[4],
        pentagons=faces[5],
        combs_by_pair=counts,
        changed_edges=sum(labels[i] != labels[k] for i, k in edges),
        equal_endpoint_edges=len(endpoint),
        charts=chart_count,
        grafts=graft_count,
        comb_grafts=active,
    )


def interval_currents(tree):
    """Postorder list (i,j,S) for the current chi_S E_ij, S in raw leaf bits."""
    if isinstance(tree, int):
        return [(tree, tree + 1, 1 << tree)]
    a, b = map(interval_currents, tree)
    i, k, s = a[-1]
    start, h, t = b[-1]
    if k != start or i == h:
        raise ArithmeticError("matrix units")
    return a + b + [(i, h, s ^ t)]


def walsh():
    """Detect one-edge changes with fixed characters on depth parity."""
    info = json.loads((ARCHIVE / "campaign7/geometry.json").read_text())["rotations"]
    trees = planar(0, 8)
    ids = {t: i for i, t in enumerate(trees)}
    pairs = [(i, ids[u]) for i, t in enumerate(trees) for u in rotations(t) if i < ids[u]]
    signatures = []
    for t in trees:
        log = interval_currents(t)
        if [s for _, _, s in log] != clades(t) or log[-1] != (0, 8, 255):
            raise ArithmeticError("interval residues")
        x = 0
        for _, _, s in log[:-1]:
            x ^= s
        signatures.append(min(x, x ^ 255))

    def gap(i, k):
        return signatures[i] ^ signatures[k]

    def change(i, k, key):
        return info[key][i] != info[key][k]

    cross = Counter(
        (comb_pair(trees[i]) != comb_pair(trees[k]), change(i, k, "fixed"), change(i, k, "best"))
        for i, k in pairs
    )
    # Upper witnesses are even probes. Lower witnesses are vertices of a
    # clique in the graph on masks with the required XOR differences.
    witnesses = [
        ("fixed", [195, 216], [0, 2, 20]),
        ("best", [129, 90, 108], [0, 2, 4, 9, 57]),
        ("either", [129, 90, 108], [0, 2, 4, 9, 19]),
        (
            "all",
            [132, 10, 144, 34, 192],
            [0, 2, 4, 6, 8, 10, 12, 14, 16, 18, 20, 22, 24, 26, 28, 52, 116],
        ),
    ]
    screens = {}
    for key, probes, clique in witnesses:

        def needed(i, k):
            if key == "all":
                return True
            if key == "either":
                return change(i, k, "fixed") or change(i, k, "best")
            return change(i, k, key)

        def fires(x):
            return any((q & x).bit_count() % 2 for q in probes)

        required = [gap(i, k) for i, k in pairs if needed(i, k)]
        if not all(map(fires, required)) or any(q.bit_count() % 2 for q in probes):
            raise ArithmeticError("missed rotation")
        if len(clique) <= 1 << (len(probes) - 1) or not {
            a ^ b for a, b in combinations(clique, 2)
        } <= set(required):
            raise ArithmeticError("lower witness")
        screens[key] = dict(
            probes=probes,
            clique=clique,
            required=len(required),
            differences=len(set(required)),
            flagged=sum(fires(gap(i, k)) for i, k in pairs),
        )
    lost = [
        (i, k)
        for i, k in combinations(range(len(trees)), 2)
        if not gap(i, k) and (change(i, k, "fixed") or change(i, k, "best"))
    ]
    i, k = lost[0]
    return dict(
        comb_fixed_best=[[*key, n] for key, n in sorted(cross.items())],
        screens=screens,
        depth_classes=len(set(signatures)),
        unequal_cost_collisions=len(lost),
        collision=[[v, signatures[v], info["fixed"][v], info["best"][v]] for v in (i, k)],
    )


def coefficients(m, charges):
    """Accumulate (failure mask, owner mask, total charge) by their union."""
    a = [[0] * (1 << m) for _ in range(m)]
    for f, u, c in charges:
        for i in j.indices(u):
            a[i][f | u] += c
    return a


def upper(a):
    return [j.e.zeta(row[::-1])[::-1] for row in a]


def differences(a):
    """For each support, adjacent differences in increasing label order."""
    for mask in range(1, 1 << len(a)):
        labels = j.indices(mask)
        prev = a[next(labels)][mask]
        for i in labels:
            value = a[i][mask]
            yield prev - value
            prev = value


def reconstruct(m, values, from_currents):
    """Fix the largest-label entry at zero for each support, then invert if needed."""
    stream = iter(values)
    a = [[0] * (1 << m) for _ in range(m)]
    for mask in range(1, 1 << m):
        labels = list(j.indices(mask))
        acc = 0
        for i in labels[1:]:
            acc += next(stream)
            a[i][mask] = -acc
        for i in labels:
            a[i][mask] += acc
    if next(stream, None) is not None:
        raise ValueError("trailing entry")
    if from_currents:
        for i, row in enumerate(a):
            # Upper Mobius inversion on masks containing i.
            for k in range(m):
                if k == i:
                    continue
                step = 1 << k
                for start in range(0, len(row), 2 * step):
                    for s in range(start, start + step):
                        row[s] -= row[s + step]
        # A larger support may have a different last label. Restore the
        # descending-order reference after subtracting its constant.
        for mask in range(1, 1 << m):
            last = a[mask.bit_length() - 1][mask]
            for i in j.indices(mask):
                a[i][mask] -= last
    return a


def reference_cost(a):
    return sum(a[s.bit_length() - 1][s] for s in range(1, 1 << len(a)))


def solve(a, base):
    cost, order, ties = j.exact(len(a), [j.e.zeta(row)[::-1] for row in a])
    return dict(cost=base + cost, order=list(order), ties=ties)


def trade(work):
    data = json.loads((ARCHIVE / "campaign18/schedules.json").read_text())
    masks = data["reference"]["masks"]
    groups = j.grouped(work)
    weights = [x - y for x, y in zip(*data["multiplicities"], strict=True)]
    m = len(work)
    out = {}
    for mode in ("unit", "nodes"):
        owner = (
            {u: len(ns) for u, ns in groups.items()}
            if mode == "nodes"
            else {1 << i: 1 for i in range(m)}
        )
        a = coefficients(
            m,
            (
                (f, u, w * c)
                for f, w in zip(masks, weights, strict=True)
                if w
                for u, c in owner.items()
            ),
        )
        c = upper(a)
        # Compare A minus B, always in repository order, 5 before 11.
        nonzero = [s for s in range(1, 1 << m) if len({c[i][s] for i in j.indices(s)}) > 1]
        if nonzero != [(1 << m) - 1]:
            raise ArithmeticError("distinguishing supports")

        def direct(before, after):
            return sum(
                w
                * v
                * (
                    int(bool(u & before) or not (f & before))
                    - int(bool(u & after) or not (f & after))
                )
                for f, w in zip(masks, weights, strict=True)
                if w and f & ~(before | after) == 0
                for u, v in owner.items()
                if not u & ~(before | after)
            )

        value = c[4][-1] - c[10][-1]
        if direct(1 << 4, 1 << 10) != value:
            raise ArithmeticError("final swap")
        out[mode] = dict(
            first_arity=m,
            difference_5_11=value,
            adjacent=list(differences(c))[-(m - 1) :],
            common_plan_excess=data["orders"][mode]["excess"],
        )
    return out


def pack_local(m, charges):
    """Send only occupied adjacent differences, without a dense price table."""
    entries = Counter()
    base = 0
    for f, u, c in charges:
        mask = f | u
        if u & (1 << (mask.bit_length() - 1)):
            base += c
        labels = j.indices(mask)
        prev = (u >> next(labels)) & 1
        for k, i in enumerate(labels):
            curr = (u >> i) & 1
            if prev != curr:
                entries[mask, k] += (prev - curr) * c
            prev = curr

    # Number of coordinates strictly before mask is the total number of
    # set bits on [0,mask) minus the number of nonempty supports there.
    def offset(mask):
        s = 1 - mask
        step = 1
        while step < mask:
            q, r = divmod(mask, 2 * step)
            s += q * step + max(0, r - step)
            step *= 2
        return s

    keys, values = array("I"), array("i")
    for (mask, k), v in sorted(entries.items()):
        if v:
            keys.append(offset(mask) + k)
            values.append(v)
    keys.append(offset(1 << m))
    return base, (keys, values)


def packet_size(packet):
    if any(field.itemsize != 4 for field in packet):
        raise ArithmeticError("requires 32-bit array fields")
    return sum(len(field) * field.itemsize for field in packet)


def fresh(g, roots):
    panel = json.loads((ARCHIVE / "campaign17/schedules.json").read_text())
    previous = json.loads((ARCHIVE / "campaign18/comparisons.json").read_text())
    old = {(p["name"], p["mode"]): p for p in previous}
    cal = j.calibration()
    results = []
    for k, (name, record) in enumerate(panel["fresh"].items()):
        rows = j.fresh_batch(k, name)
        if j.record(g, roots, rows) != record["reference"]:
            raise ArithmeticError("batch reference")
        masks, work, width = j.t.compile_batch(g, roots, rows)
        cost, _ = j.e.charge(g, [dict(zip(j.ascii_lowercase, q)) for q in rows], cal)
        groups = j.grouped(work)
        flags = j.failures(masks, len(rows))
        m = len(work)
        for mode, charges in (("width", width), ("calibrated", cost)):

            def records():
                for f, row in zip(flags, charges, strict=True):
                    for u, ns in groups.items():
                        yield f, u, sum(row[v] for v in ns)

            base, local = pack_local(m, records())
            restored = reconstruct(m, unpack(local), False)
            result = solve(restored, base)
            # Independent path via all nested scalar coefficients.
            a = coefficients(m, records())
            currents = sparse(list(differences(upper(a))))
            if restored != reconstruct(m, unpack(currents), True) or base != reference_cost(a):
                raise ArithmeticError("inverse")
            anchored = sparse(
                [
                    restored[i][s]
                    for s in range(1, 1 << m)
                    for i in j.indices(s)
                    if i != s.bit_length() - 1
                ]
            )
            r = record[mode]
            if result != dict(cost=r["exact"]["cost"], order=r["exact"]["order"], ties=r["ties"]):
                raise ArithmeticError("price or plan")
            results.append(
                dict(
                    name=name,
                    mode=mode,
                    **result,
                    dense=4 * local[0][-1],
                    anchored=packet_size(anchored),
                    previous=old[name, mode]["sparse"],
                    current=packet_size(currents),
                    local=packet_size(local),
                )
            )
    return results


def run():
    g, roots, _ = j.p.graph()
    _, work, _ = j.t.compile_batch(g, roots, [j.p.point(0, 0, 5)])
    batches = fresh(g, roots)
    return dict(
        walsh=walsh(),
        trees=[geometry(d) for d in range(2, 9)],
        trade=trade(work),
        batches=batches,
        total_bytes={
            key: sum(r[key] for r in batches)
            for key in ("dense", "previous", "anchored", "current", "local")
        },
    )


if __name__ == "__main__":
    print(report_json(run()))
