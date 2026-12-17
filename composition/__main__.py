"""Reproduce the finite composition panels offline."""
import argparse
from dataclasses import asdict
import json
from math import prod

from .geometry import (atom_mask, basis, evaluate, multiply, operation, outer,
                       profile, shared_input, span, unfold)
from .lift import lift
from .search import Stats, complete, lower_bound_recipes, minimum


def named_targets():
    for a, b in ((2, 2), (2, 3), (3, 3)):
        shape = (a, b, a+b-1)
        yield f"convolution_{a}_{b}", shape, operation(shape, lambda i, j: i+j)
    for n in (2, 3):
        shape = (n,)*3
        yield f"truncated_{n}", shape, operation(shape, lambda i, j: i+j if i+j < n else None)
    shape = (3,)*3
    yield "cyclic_3", shape, operation(shape, lambda i, j: (i+j) % 3)
    yield "distance", shape, operation(shape, lambda i, j: abs(i-j))
    inner = operation(shape, lambda i, j: (i+j) % 3)
    outer_table = operation(shape, lambda i, j: abs(i-j))
    yield "shared", *shared_input((shape, inner), (shape, outer_table))
    yield "bitwise_meet", (4,)*3, operation((4,)*3, lambda i, j: i & j)
    yield "matmul_2", (4,)*3, multiply(2)


def examples():
    report = {}
    for name, shape, t in named_targets():
        witness, trace = minimum(shape, t, max_slack=1)
        target = tuple((t >> i) & 1 for i in range(prod(shape)))
        p = profile(shape, t)
        row = dict(shape=shape, profile=asdict(p), lower=p.lower, rank=len(witness),
                   masks=witness, signed=lift(shape, witness, target) is not None,
                   trace={k: asdict(s) for k, s in trace.items()})
        if name == "cyclic_3":
            bases = list(lower_bound_recipes(shape, t))
            if len(bases) != 3 or any(lift(shape, b, target) is not None for b in bases):
                raise ArithmeticError("cyclic lift obstruction changed")
            five = ((1, 3, 3), (3, 5, 6), (5, 6, 5), (7, 3, 3), (7, 7, 7))
            row["all_binary_minima"] = bases
            row["signed_five"] = lift(shape, five, target)
            if row["signed_five"] is None:
                raise ArithmeticError("cyclic witness failed")
        if name == "matmul_2":
            row["ordering"] = {}
            for rule in ("weight", "mass", "moments"):
                stats = Stats()
                if complete(shape, t, len(witness), stats=stats, steering=rule, max_slack=1) is None:
                    raise ArithmeticError("steering lost a solution")
                row["ordering"][rule] = asdict(stats)
            capped = complete(shape, t, len(witness), cap=2)
            if capped is None or lift(shape, capped, target) is None:
                raise ArithmeticError("missing signed cap-two solution")
            row["cap_two"] = capped
        report[name] = row
    return report


def strassen_checks():
    """Exhaust first moves for six terms, then all second moves at one seven-term root."""
    from collections import Counter
    from itertools import product

    shape = (4,)*3
    target = multiply(2)
    atoms = list(product(range(1, 16), repeat=3))
    matrices = [outer(u, v, 4) for u, v in product(range(1,16), repeat=2)]
    survivors = []
    first = []
    for g in atoms:
        residual = target ^ atom_mask(shape, g)
        p = profile(shape, residual)
        first.append((sum(p.moment()), g))
        if max(p.moment()) > 40:
            continue
        w = span(basis(unfold(shape, residual)[0]))
        counts = Counter(min(x ^ y for y in w) for x in matrices)
        inside = counts.pop(0, 0)
        if len(w) != 16 or inside != 1 or max(counts.values()) != 3:
            raise ArithmeticError("unexpected coset profile")
        survivors.append(g)
    _, root = min(first)
    scores = []
    for g in atoms:
        if g == root:
            continue
        residual = target ^ evaluate(shape, (root, g))
        p = profile(shape, residual)
        if max(p.ranks) != 4:
            raise ArithmeticError("unexpected slack")
        scores.append((sum(p.moment()), sum(p.moment(2)), g,
                       complete(shape, residual, 5) is not None))
    lowest = min(scores)[0]
    tied = [row for row in scores if row[0] == lowest]
    return dict(passing_first=len(survivors), root=root, seconds=len(scores),
                successful=sum(row[-1] for row in scores), best_tie=sorted(tied))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=("examples", "strassen", "recovery", "hosts"))
    parser.add_argument("--cache", help="optional verified offline JKU cache for recovery")
    args = parser.parse_args()
    if args.cache and args.panel != "recovery":
        parser.error("--cache applies only to recovery")
    if args.panel == "examples":
        result = examples()
    elif args.panel == "strassen":
        result = strassen_checks()
    elif args.panel == "hosts":
        from .hosts import replay
        result = replay()
    else:
        from .recovery import deletion_panel, descend, sources
        result = {name: dict(deletions=deletion_panel(scheme), descent=descend(scheme))
                  for name, scheme in sources(args.cache)}
    print(json.dumps(result, indent=2, sort_keys=True))


if __name__ == "__main__":
    main()
