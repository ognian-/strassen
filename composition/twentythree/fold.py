"""An edit congruence with separate or simultaneous price queries."""

import json
from functools import reduce
from itertools import product
from operator import and_


def analyze(options):
    n = len(options[0])
    assert n & (n - 1) == 0 and all(len(row) == n for row in options)
    compatible = []
    blockers = []
    for d in range(n):
        bad = next(
            (
                [d, j, x]
                for j, row in enumerate(options)
                for x in range(n)
                if not row[x] & row[x ^ d]
            ),
            None,
        )
        if bad:
            blockers.append(bad)
        else:
            compatible.append(d)
    members = set(compatible)
    violation = next(
        ([x, y, x ^ y] for x in compatible for y in compatible if x ^ y not in members),
        None,
    )
    if 0 not in members:
        return dict(blockers=blockers[:1], possible=False)

    def inspect(group):
        choices = []
        for x in range(n):
            if any(x ^ d < x for d in group):
                continue
            menu = []
            for j, row in enumerate(options):
                opts = reduce(and_, (row[x ^ d] for d in group))
                if not opts:
                    return [x, j], None
                menu.append((opts & -opts).bit_length() - 1)
            choices.append([x, menu])
        return None, choices

    joint = None if violation else inspect(compatible)[0]
    # Clearing and setting force closure under retaining any subset of bits.
    best = []
    failures = []
    for mask in sorted(compatible, key=lambda d: (-d.bit_count(), d)):
        if best and mask.bit_count() < best[0][0].bit_count():
            break
        group = [d for d in range(n) if d & ~mask == 0]
        if not members.issuperset(group):
            continue
        miss, choices = inspect(group)
        if miss:
            failures.append([mask, *miss])
        else:
            best.append([mask, choices])
    mask, choices = best[0]
    names = {x: i for i, (x, menu) in enumerate(choices)}
    lookup = lambda x: names[x & ~mask]
    steps = []
    for x, menu in choices:
        steps.append(
            [
                [lookup(y) for y in (x ^ u, x | u, x & ~u)]
                for u in (1 << j for j in range(n.bit_length() - 1))
            ]
        )
    for m in range(n):
        i = lookup(m)
        assert all(row[m] >> h & 1 for row, h in zip(options, choices[i][1]))
        for j, t in enumerate(steps[i]):
            u = 1 << j
            assert t == [lookup(m ^ u), lookup(m | u), lookup(m & ~u)]
    return dict(
        possible=True,
        compatible=compatible,
        nonclosure=violation,
        joint_obstruction=joint,
        blockers=blockers,
        failures=failures,
        states=len(steps),
        all_maxima=[x[0] for x in best],
        decoder=choices,
        transitions=steps,
    )


def run(times, inputs):
    panel = json.loads((inputs / "dispatch.json").read_text())
    out = {}
    for k, data in panel.items():
        tables = data["before"]
        first = [[v & -v for v in row] for row in tables]
        out[k] = dict(
            known=analyze(tables), first=analyze(first), late=analyze([data["after"]])
        )
    # Exhaust every nonempty menu on four states and three possible decisions.
    counts = [0] * 3
    examples = {}
    for row in product(range(1, 8), repeat=4):
        r = analyze([row])
        code = 2 if r["nonclosure"] else 1 if r["joint_obstruction"] else 0
        counts[code] += 1
        examples.setdefault(code, [row, r])
    out.update(counts=counts, examples=examples)
    return out
