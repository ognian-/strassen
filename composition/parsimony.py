"""Campaign VII pilot. Parsimony on input trees and shared arithmetic paths."""

import json
from collections import Counter, deque
from functools import lru_cache
from itertools import permutations, product
from pathlib import Path

from .cancellation import execute, orient, trace
from .geometry import indices
from .recovery import TARGET
from .shared import Circuit
from .six.steiner import automorphisms, normalize, permute, tree

BALANCED = (((0, 1), (2, 3)), ((4, 5), (6, 7)))
COMB = (((((((0, 1), 2), 3), 4), 5), 6), 7)
HOSTS = Path(__file__).resolve().parents[1] / "artifacts" / "campaign6" / "compiler.json"


def walsh(values):
    """Unnormalized integer transform with natural row order."""
    data = list(values)
    n = len(data)
    if not n or n & (n - 1):
        raise ValueError("power of two required")
    step = 1
    while step < n:
        for i in range(0, n, 2 * step):
            for j in range(i, i + step):
                a, b = data[j], data[j + step]
                data[j], data[j + step] = a + b, a - b
        step *= 2
    return data


def clades(t):
    if isinstance(t, int):
        return [1 << t]
    a, b = map(clades, t)
    return a + b + [a[-1] | b[-1]]


def fitch(t, x):
    """Return possible optimal root states as a bit set, and the change count."""
    if isinstance(t, int):
        return 1 << (x >> t & 1), 0
    (a, c), (b, d) = (fitch(child, x) for child in t)
    return (a & b or a | b), c + d + int(not a & b)


def change_polynomials(n, splits):
    """Count edge subsets by size and XOR of their descendant masks, up to complement."""
    size = 1 << (n - 1)
    spectra = []
    for u in range(size):
        row = [1]
        for s in splits:
            sign = (-1) ** ((u & normalize(n, s)).bit_count())
            row = [a + sign * b for a, b in zip(row + [0], [0] + row)]
        spectra.append(row)
    result = []
    for degree in zip(*spectra):
        coeff = walsh(degree)
        if any(c < 0 or c % size for c in coeff):
            raise ArithmeticError("invalid inverse")
        result.append(tuple(c // size for c in coeff))
    return list(zip(*result))


def graph(n, splits):
    edges = []
    for x in range(1 << (n - 1)):
        edges.append({normalize(n, x ^ s): s for s in splits if x & s in (0, s)})
    return edges


def distances(edges, source):
    dist = {source: 0}
    queue = deque([source])
    while queue:
        x = queue.popleft()
        for y in edges[x]:
            if y not in dist:
                dist[y] = dist[x] + 1
                queue.append(y)
    return [dist[i] for i in range(len(edges))]


def path_cost(t, x, y):
    """Minimum legal clade flips between arbitrary endpoints, up to global sign.

    A whole-clade flip can occur only at a uniform state. From the first
    such state to the last, zero or one flips suffice. Without a whole-clade
    flip the children are independent. Compute both final orientations.
    """

    @lru_cache(None)
    def walk(node, a, b):
        if isinstance(node, int):
            return ((a ^ b) >> node) & 1

        def below(r, s):
            return walk(node[0], r, s) + walk(node[1], r, s)

        # The bit masks 0 and -1 restrict to the two constant states.
        return min(below(a, b), below(a, 0) + 1 + below(-1, b), below(a, -1) + 1 + below(0, b))

    return min(walk(t, x, y), walk(t, x, ~y))


def correlate(space, values):
    """Sum values over every translate of a binary linear space."""
    indicator = [int(i in space) for i in range(len(values))]
    scores = walsh(a * b for a, b in zip(walsh(indicator), walsh(values)))
    if any(v % len(values) for v in scores):
        raise ArithmeticError("inexact correlation")
    return [v // len(values) for v in scores]


def rows(n, order):
    return [sum(((i & j).bit_count() % 2) << k for k, j in enumerate(order)) for i in range(n)]


@lru_cache(None)
def spaces(n):
    result = {}
    for p in permutations(range(n)):
        code = tuple(sorted(normalize(n, r) for r in rows(n, p)))
        result.setdefault(code, p)
    return result


def replay(n, order, z, moves):
    """Check twice each half-sum, keeping the signs of the original wires."""
    root = tuple(1 - 2 * (z >> j & 1) for j in range(n))
    forms = {0: root}
    for x, y, s in moves:
        if x & s not in (0, s) or y in forms or normalize(n, x ^ s) != y:
            raise ArithmeticError("illegal patch")
        v = forms[x]
        sign = 1 if y == x ^ s else -1
        factor = 2 if x & s else -2
        forms[y] = tuple(sign * (v[i] + (factor * root[i] if s >> i & 1 else 0)) for i in range(n))
    for i, r in enumerate(rows(n, order)):
        x = normalize(n, z ^ r)
        actual = forms[x]
        sign = 1 if x == z ^ r else -1
        if any(actual[k] * sign != (-1) ** ((i & j).bit_count()) for k, j in enumerate(order)):
            raise ArithmeticError("wrong signed output")


def pilot(t, symmetries=()):
    nodes = clades(t)
    n = nodes[-1].bit_length()
    splits = nodes[:-1]
    edges = graph(n, splits)
    d = [[path_cost(t, x, y) for y in range(len(edges))] for x in range(len(edges))]
    if any(row != distances(edges, x) for x, row in enumerate(d)):
        raise ArithmeticError("path recurrence mismatch")
    poly = change_polynomials(n, splits)
    for x, coeff in enumerate(poly):
        first = next(j for j, c in enumerate(coeff) if c)
        if first != d[0][x] or first != fitch(t, x)[1]:
            raise ArithmeticError("parsimony mismatch")

    # Exhaust all placements. Only the exact cost oracle uses tree symmetries.
    results = []
    cache = {}
    for code, p in spaces(n).items():
        unary = correlate(code, d[0])
        kernel = [min(d[0][x], min(d[x][x ^ r] for r in code if r)) for x in range(len(edges))]
        near = correlate(code, kernel)
        for z in range(len(edges)):
            targets = tuple(sorted(z ^ r for r in code))
            if z != targets[0]:
                continue
            profile = sorted(d[0][x] for x in targets)
            check = sum(min([d[0][x]] + [d[x][y] for y in targets if x != y]) for x in targets)
            if unary[z] != sum(profile) or near[z] != check:
                raise ArithmeticError("wrong Walsh score")
            if targets not in cache:
                moves = tree(edges, targets)
                replay(n, p, z, moves)
                cache[targets] = len(moves)
                for a in symmetries:
                    image = tuple(sorted(permute(a, x) for x in targets))
                    cache[image] = len(moves)
            results.append(
                dict(
                    order=p,
                    center=z,
                    profile=profile,
                    unary=unary[z],
                    near=near[z],
                    moves=cache[targets],
                )
            )

    def winners(key):
        value = min(r[key] for r in results)
        best = [r for r in results if r[key] == value]
        return dict(score=value, count=len(best), prices=Counter(r["moves"] for r in best))

    joint = Counter((r["unary"], r["near"], r["moves"]) for r in results)
    best = min(results, key=lambda r: r["moves"])
    peer = next(
        (
            r
            for r in results
            if r["order"] == best["order"]
            and r["profile"] == best["profile"]
            and r["moves"] > best["moves"]
        ),
        None,
    )
    for witness in (best, peer):
        if witness is None:
            continue
        z = witness["center"]
        outputs = [normalize(n, r ^ z) for r in rows(n, witness["order"])]
        moves = tree(edges, sorted(outputs))
        replay(n, witness["order"], z, moves)
        if len(moves) != witness["moves"]:
            raise ArithmeticError("witness and orbit prices differ")
        witness.update(outputs=outputs, changes=moves)
    return dict(
        cases=len(results),
        pairs_checked=len(edges) ** 2,
        strict_gaps=sum(
            d[x][y] > d[0][x ^ y] for x in range(len(edges)) for y in range(len(edges))
        ),
        unary=winners("unary"),
        near=winners("near"),
        exact=winners("moves"),
        best=best,
        peer=peer,
        histogram=[(*k, v) for k, v in sorted(joint.items())],
    )


def dense():
    return dict(balanced=pilot(BALANCED, automorphisms(8)), comb=pilot(COMB))


def stage_rows(stage):
    return tuple(
        tuple(v if ref > 0 else -v for v in stage["wires"][abs(ref) - 1])
        for ref in stage["outputs"]
    )


def patch_scores(forms, block):
    """Net gain over independent evaluation for every signing up to global sign."""
    k = len(block)
    gain = [1 - k] * (1 << (k - 1))
    for row in forms:
        missing = sum(not row[j] for j in block)
        if k - 2 * missing <= 1:
            continue
        samples = [0] * len(gain)
        samples[0] = row[block[0]]
        for i, j in enumerate(block[1:]):
            samples[1 << i] = row[j]
        for z, dot in enumerate(walsh(samples)):
            gain[z] += max(0, abs(dot) - 1 - missing)
    return gain


def patches(rows, axis):
    """One layer of disjoint signed subtree sums. Pay for each sum once."""
    width = len(rows[0])
    forms = sorted(set(map(orient, rows)))
    weights = {}
    for mask in range(1, 1 << width):
        if mask.bit_count() < 2:
            continue
        scores = patch_scores(forms, tuple(indices(mask)))
        if max(scores) > 0:
            weights[mask] = scores

    def choose(signed=True, cap=width):
        @lru_cache(None)
        def solve(x):
            if not x:
                return 0, ()
            first = x & -x
            best = solve(x ^ first)
            for m, prices in weights.items():
                if not m & first or m & ~x or m.bit_count() > cap:
                    continue
                remaining, parts = solve(x ^ m)
                gain = max(prices) if signed else prices[0]
                if gain + remaining > best[0]:
                    best = gain + remaining, ((m, prices.index(gain)),) + parts
            return best

        return solve((1 << width) - 1)

    gates = []

    def combine(refs):
        v, *rest = refs
        for w in rest:
            gates.append((v, w))
            v = width + len(gates)
        return v

    saved, policy = choose()
    blocks = []
    for mask, z in policy:
        signed = [(j, 1 - 2 * ((z << 1) >> k & 1)) for k, j in enumerate(indices(mask))]
        blocks.append((signed, combine([s * (j + 1) for j, s in signed])))
    outputs = {}
    for row in forms:
        refs = []
        residual = list(row)
        for block, wire in blocks:
            dot = sum(s * row[j] for j, s in block)
            missing = sum(not row[j] for j, s in block)
            if abs(dot) <= 1 + missing:
                continue
            sign = 1 if dot > 0 else -1
            refs.append(sign * wire)
            for j, s in block:
                residual[j] -= sign * s
        for j, t in enumerate(residual):
            refs.extend([(j + 1) if t > 0 else -(j + 1)] * abs(t))
        outputs[row] = combine(refs)
    result = tuple(outputs[orient(v)] * next(x for x in v if x) for v in rows)
    program = Circuit(0, tuple(gates), result)
    trace(program, rows)
    reverse = program.transpose(width)
    trace(reverse, tuple(zip(*rows)))
    base = sum(sum(map(abs, r)) - 1 for r in forms)
    offset = len(rows) - width if axis == 2 else 0
    after = len(reverse.gates) if axis == 2 else len(gates)
    if base + offset - saved != after:
        raise ArithmeticError("wrong stage cost")
    return dict(
        base=base + offset,
        positive=base + offset - choose(False)[0],
        pairs=base + offset - choose(cap=2)[0],
        after=after,
        blocks=[b for b, _ in blocks],
        gates=program.gates,
        outputs=program.outputs,
    )


def matrix():
    results = {}
    units = [tuple(int(i == j) for j in range(9)) for i in range(9)]
    for name, host in json.loads(HOSTS.read_text()).items():
        stages = [patches(stage_rows(s), axis) for axis, s in enumerate(host["original"])]
        if tuple(x for a, b in product(units, repeat=2) for x in execute(stages, a, b)) != TARGET:
            raise ArithmeticError("wrong ordered coefficient")
        totals = {
            key: sum(s[key] for s in stages) for key in ("base", "positive", "pairs", "after")
        }
        results[name] = dict(**totals, vi=host["cost"], stages=stages)
    return results


def run():
    return dict(dense=dense(), matrix=matrix())


if __name__ == "__main__":
    from .campaign6 import report_json

    print(report_json(run()))
