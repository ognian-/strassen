"""Campaign XVII pilot. Recover an optimal order or one common legal move tree."""

import json
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, permutations, product
from math import factorial
from pathlib import Path
from string import ascii_lowercase

from . import parsimony as p
from .campaign6 import report_json
from .eight.execution import charge, zeta
from .geometry import indices
from .ownership import schedule, union_all, unions
from .residuals import almost, constraints, graph, replay
from .seven.geometry import placements
from .seven.trees import program
from .six.steiner import tree
from .six.transfer import compile_batch, lazy

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts"
ACTIVE = (4, 5, 8, 11)  # One-based residual numbers throughout the report.


def four(failures, labels, triple):
    """Check all four-bit restrictions by counting slots and by character inversion."""
    counts = [failures.count(s) for s in range(16)]
    characters = p.walsh(counts)
    intersections = [sum(f & s == s for f in failures) for s in range(16)]
    marked = []
    for s in range(16):
        # Ordered choices in the power. Only square-free terms can contribute.
        coefficient = sum(
            sum(set(word) == set(indices(s)) for word in product(indices(f), repeat=s.bit_count()))
            for f in failures
        )
        marked.append(coefficient)
        if coefficient != factorial(s.bit_count()) * intersections[s]:
            raise ArithmeticError("marked Pascal coefficient")
    signed = [(-1) ** s.bit_count() * n for s, n in enumerate(intersections)]
    live = [sum(not f & s for f in failures) for s in range(16)]
    if zeta(signed) != live or zeta(characters) != [v << i.bit_count() for i, v in enumerate(live)]:
        raise ArithmeticError("survivor transform")
    prices = []
    for perm in permutations(range(4)):
        mask = cost = 0
        for i in perm:
            cost += live[mask]
            mask |= 1 << i
        direct = sum(next(j for j, i in enumerate(perm, 1) if f >> i & 1) for f in failures)
        if cost != direct:
            raise ArithmeticError("order price")
        prices.append((cost, [labels[i] for i in perm]))
    best = min(prices)[0]
    return dict(
        failures=failures,
        histogram=Counter(f.bit_count() for f in failures),
        through_pairs=[v for i, v in enumerate(intersections) if i.bit_count() <= 2],
        triple=[intersections[triple], characters[triple], marked[triple]],
        prices=Counter(c for c, _ in prices),
        best=best,
        orders=[order for c, order in prices if c == best],
    )


def synthetic():
    return [
        four([x for x in range(16) if (x & s).bit_count() % 2], (1, 2, 3, 4), 7) for s in (7, 11)
    ]


def point(x, y, j):
    """Toggle Q4 and Q8, choosing Q5 or Q11 as the other failure."""
    env = dict(zip(ascii_lowercase, almost(True), strict=True))
    env.update(e=32 + x, v=2 + y)
    if j == 0:
        env.update(e=0, o=1)
    if j == 11:
        e = env["e"]
        o, t = 1, 0
        for _ in range(e):
            o, t = (e + 1) * o + e * (e + 2) * t, o + (e + 1) * t
        if t % e:
            raise ArithmeticError("nonintegral coordinate")
        a = t // e - 1
        env.update(a=a, m=a, y=2 * a, v=2 * a - 3 + y, x=2 * a * a - 1, o=o, s=1)
    row = tuple(env[k] for k in ascii_lowercase)
    actual = {i for i, q in enumerate(constraints(row), 1) if q}
    expected = {i for i in (4 * bool(x), 8 * bool(y), j) if i}
    if min(row) < 0 or actual != expected:
        raise ArithmeticError("residual construction")
    return row


def populations():
    common = [(1, 0, 0), (0, 2, 5), (0, 2, 11)]
    for flip in range(2):
        varying = [(x, y, 11 if x ^ y ^ flip else 5) for x, y in product(range(2), repeat=2)]
        yield [point(*args) for args in varying + common]


def projected(batch):
    """Keep only failures outside each consumer set. Check every useful prefix."""
    masks, work, prices = batch
    owners = defaultdict(list)
    for j in indices(union_all(work)):
        owners[sum((w >> j & 1) << i for i, w in enumerate(work))].append(j)
    rejected = unions(masks)
    cells = 0
    for u, nodes in owners.items():
        other = [i for i in range(len(masks)) if not u >> i & 1]
        hist = [0] * (1 << len(other))
        costs = [sum(row[j] for j in nodes) for row in prices]
        for r, amount in enumerate(costs):
            f = sum((masks[i] >> r & 1) << k for k, i in enumerate(other))
            hist[f] += amount
        # Expand only the query indices for this independent check.
        prefixes = unions([1 << i for i in other])
        for s, value in zip(prefixes, reversed(zeta(hist)), strict=True):
            if value != sum(c for i, c in enumerate(costs) if not rejected[s] >> i & 1):
                raise ArithmeticError("consumer projection")
        cells += len(hist)
    return len(owners), cells


def jones():
    g, roots, _ = graph()
    a, b = populations()
    results = []
    for rows in (a, b, a + b):
        masks, work, prices = compile_batch(g, roots, rows)
        unit = schedule(len(rows), masks)
        shared = schedule(len(rows), masks, work)
        order = shared["order"]
        replayed = [replay(g, roots, dict(zip(ascii_lowercase, row)), order) for row in rows]
        if any(ok for ok, _ in replayed) or sum(c for _, c in replayed) != shared["cost"]:
            raise ArithmeticError("node count")
        failures = [
            sum((masks[i - 1] >> j & 1) << k for k, i in enumerate(ACTIVE))
            for j in range(len(rows))
        ]
        r = four(failures, ACTIVE, 7)
        if r["best"] != unit["cost"]:
            raise ArithmeticError("unit pricing")
        stop = max(i for i, n in enumerate(shared["newly_rejected"]) if n)
        results.append(dict(**r, nodes=shared["cost"], prefix=[j + 1 for j in order[: stop + 1]]))
    # Use the combined population and input-dependent operand charges.
    groups, cells = projected((masks, work, prices))
    return dict(labels=ACTIVE, batches=results, groups=groups, projected_cells=cells)


def widths():
    g, roots, _ = graph()
    table = json.loads((ARCHIVE / "campaign9/calibration.json").read_text())
    out = []
    for value in (1, 1 + (1 << 1024)):
        env = dict(zip(ascii_lowercase, almost(True), strict=True))
        env["g"] = value
        row = tuple(env.values())
        masks, work, prices = compile_batch(g, roots, [row])
        calibrated, peak = charge(g, [env], table)
        if peak > max(table["widths"]) or [i for i, v in enumerate(masks, 1) if v] != [2, 5]:
            raise ArithmeticError("width control")
        for i in (2, 5):
            nodes = list(indices(work[i - 1]))
            price = sum(prices[0][j] for j in nodes)
            if lazy(g, roots, row, [i - 1]) != (0, 1, len(nodes), price):
                raise ArithmeticError("lazy width")
            out.append(
                dict(
                    g_bits=value.bit_length(),
                    test=i,
                    width=price,
                    calibrated=sum(calibrated[0][j] for j in nodes),
                )
            )
    return out


def fits(edges, terminals, budget):
    """Can the root and terminals lie in a connected set of <= budget+1 vertices?"""
    adj = [sum(1 << j for j in v) for v in edges]

    @cache
    def visit(mask):
        if mask.bit_count() > budget + 1:
            return False
        rest = mask
        choices = None
        while rest:
            front = rest & -rest
            border = 0
            while front:
                step = front & -front
                rest ^= step
                border |= adj[step.bit_length() - 1]
                front = border & rest
            if rest == 0 and choices is None:
                return True
            if mask.bit_count() == budget + 1:
                return False
            boundary = border & ~mask
            if choices is None or boundary.bit_count() < choices.bit_count():
                choices = boundary
        # A connected extension must hit the boundary of this component.
        while choices:
            step = choices & -choices
            if visit(mask | step):
                return True
            choices ^= step
        return False

    answer = visit(1 | sum(1 << x for x in set(terminals)))
    visit.cache_clear()
    return answer


def witness(shape, order, centre):
    edges = p.graph(8, p.clades(shape)[:-1])
    targets = [p.normalize(8, x ^ centre) for x in p.rows(8, order)]
    changes = tree(edges, sorted(targets))
    p.replay(8, order, centre, changes)
    checked = program(shape, order, centre, changes)
    dist = p.distances(edges, 0)
    return dict(
        order=order,
        centre=centre,
        targets=targets,
        profile=sorted(dist[x] for x in targets),
        changes=changes,
        core=checked["core"],
        restored=checked["charged"],
    )


def measurements(differences):
    """Fixed raw bits and fixed parity checks distinguishing every conflicting pair."""
    diffs = sorted(differences)
    full = (1 << len(diffs)) - 1
    covers = [sum((d >> j & 1) << i for i, d in enumerate(diffs)) for j in range(56)]
    if any((u | v) == full for u, v in combinations(covers, 2)):
        raise ArithmeticError("two raw bits suffice")
    raw = next(
        (i, j, k)
        for i, j, k in combinations(range(56), 3)
        if covers[i] | covers[j] | covers[k] == full
    )
    # A parity's separation pattern is the XOR of its individual patterns.
    span = {0: ()}
    for j, c in enumerate(covers):
        for v, a in list(span.items()):
            if v ^ c not in span or len(span[v ^ c]) > len(a) + 1:
                span[v ^ c] = a + (j,)
    _, a, b = min(
        (len(a) + len(b), a, b) for u, a in span.items() for v, b in span.items() if u | v == full
    )
    return dict(raw=raw, parity=[a, b], differences=diffs, patterns=len(span))


def census():
    previous = json.loads((ARCHIVE / "campaign7/trees.json").read_text())
    ps = list(placements())
    matches = []
    differences = set()
    examples = []
    for shape_id, record in enumerate(previous):
        shape = record["shape"]
        edges = p.graph(8, p.clades(shape)[:-1])
        moves = sorted(edges[0])
        d = {i: p.distances(edges, i) for i in [0, *moves]}
        groups = defaultdict(list)
        for k, (_, targets) in enumerate(ps):
            signature = tuple(
                (d[0][x], tuple(j for j in moves if d[j][x] + 1 == d[0][x])) for x in targets
            )
            groups[signature].append(k)
        for ids in groups.values():
            if len(ids) == 1:
                continue
            prices = {record["placement_prices"][i] for i in ids}
            if len(prices) != 1:
                raise ArithmeticError("conflicting prices")
            price = prices.pop()
            matches.append([shape_id, price, ids])
            for i, j in combinations(ids, 2):
                if fits(edges, set(ps[i][0]) | set(ps[j][0]), price):
                    raise ArithmeticError("common optimal tree")
                differences.add(
                    sum(
                        (x ^ y) << (7 * h)
                        for h, (x, y) in enumerate(zip(ps[i][1], ps[j][1], strict=True))
                    )
                )
            if shape_id == 14 and ids == [37, 53]:
                for i in ids:
                    centre = ps[i][1][0]
                    order = p.spaces(8)[tuple(sorted(x ^ centre for x in ps[i][0]))]
                    w = witness(shape, order, centre)
                    if len(w["changes"]) != price or tuple(w["targets"]) != ps[i][1]:
                        raise ArithmeticError("example")
                    examples.append(w)
    return dict(
        placements=len(ps) * len(previous),
        matches=matches,
        classes=Counter(len(ids) for _, _, ids in matches),
        pairs=sum(len(ids) * (len(ids) - 1) // 2 for _, _, ids in matches),
        measurements=measurements(differences),
        examples=examples,
    )


def run():
    return dict(
        synthetic=synthetic(),
        jones=jones(),
        widths=widths(),
        balanced=[witness(p.BALANCED, tuple(range(8)), z) for z in (5, 17)],
        trees=census(),
    )


if __name__ == "__main__":
    print(report_json(run()))
