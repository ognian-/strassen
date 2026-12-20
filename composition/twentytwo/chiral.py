"""Small optimal integer prices and count probes with or without a fresh current."""

from collections import defaultdict
from functools import cache
from itertools import combinations
from math import comb

from ..twentyone.chiral import attach, control, experiment, indices, read, replay


def rulers(m, forbid_ratios, accept=None):
    """Both endpoints fixed by translation and the current span."""
    calls = 0
    for span in range(comb(m, 2), 64*m**3):
        inadmissible = {}
        for d in range(1, span+1):
            values = {d}
            if forbid_ratios:
                for h in range(1, m-1):
                    for a, b in ((2, 3), (3, 2)):
                        if d % (a**h) == 0:
                            values.add((d//(a**h))*b**h)
            inadmissible[d] = sum(1 << x for x in values if x <= span)

        def visit(row, used):
            nonlocal calls
            calls += 1
            if len(row) == m:
                return row if accept is None or accept(row) else None
            for x in range(row[-2]+1, row[-1] - (m-len(row)-1)):
                banned = used
                for y in row:
                    d = abs(y-x)
                    if banned >> d & 1:
                        break
                    banned |= inadmissible[d]
                else:
                    found = visit((*row[:-1], x, span+1), banned)
                    if found:
                        return found
            return None

        result = visit((1, span+1), inadmissible[span])
        if result:
            return result, calls
    raise ArithmeticError("cubic bound violated")


def joint_price(m):
    """Allow mixed initial readings, requiring optimal singleton depths at the end."""
    supports = {(i,j,k): tuple(s for s in range(1 << m)
                               if s.bit_count() == k and s >> i & 1 and s >> j & 1)
                for i,j in combinations(range(m), 2) for k in range(2, m+1)}
    by_label = [1 << i for i in range(m)]
    @cache
    def small(states, depth):
        if len(states) <= 1:
            return True
        if len(states) > 2**depth:
            return False
        for b in by_label:
            yes = tuple(s for s in states if s & b)
            if not yes or len(yes) == len(states):
                continue
            no = tuple(s for s in states if not s & b)
            if small(yes, depth-1) and small(no, depth-1):
                return True
        return False

    def accept(w):
        groups = defaultdict(list)
        for (i,j,k), states in supports.items():
            groups[(w[j]-w[i])*2**(k-2)*3**(m-k)].extend(states)
        possible = set(by_label)
        for values in groups.values():
            if not small(tuple(sorted(values)), m-3):
                return False
            for a,b in combinations(values, 2):
                possible.discard(a ^ b)
            if not possible:
                return False
        return True

    w, visits = rulers(m, False, accept)
    test = experiment(w)
    assert test["adaptive"][0] == m-3 and test["fixed"][0] == (m-1 if m >= 4 else 0)
    return dict(weights=w, visits=visits, span=w[-1]-1, fixed=test["fixed"], adaptive=test["adaptive"])


def fixed(m):
    """Separate all balanced disjoint differences leaving two forced labels."""
    if m == 3:
        return ()
    blocks = [x for x in range(1, 1 << m) if 2*x.bit_count() <= m
              and (2*x.bit_count() != m or not x >> (m-1))]
    diffs = [(x, y) for x, y in combinations(range(1, 1 << m), 2)
             if not (x & y) and x.bit_count() == y.bit_count() and (x | y).bit_count() <= m-2]
    all_bits = (1 << len(diffs)) - 1
    covers = {s: sum(1 << i for i, (x, y) in enumerate(diffs)
                     if (x & s).bit_count() != (y & s).bit_count()) for s in blocks}
    # A smallest block goes first. Permute labels so it is an initial segment.
    for depth in range((m-1).bit_length(), m):
        best = None
        for size in range(1, m//2+1):
            first = (1 << size)-1
            choices = [s for s in blocks if s != first and s.bit_count() >= size]
            for rest in combinations(choices, depth-1):
                n = size + sum(s.bit_count() for s in rest)
                if best and n >= best[0]:
                    continue
                seen = covers[first]
                for s in rest:
                    seen |= covers[s]
                if seen == all_bits:
                    best = n, (first, *rest)
        if best:
            return best[1]
    raise ArithmeticError("fixed singleton control")


def adaptive(n, k):
    """Minimize worst total labels under the smallest feasible depth cap."""
    root = tuple(s for s in range(1 << n) if s.bit_count() == k)
    blocks = [s for s in range(1, 1 << n) if 2*s.bit_count() <= n]
    @cache
    def solve(states, budget):
        if len(states) <= 1:
            return 0, 0
        if not budget:
            return 1000, 0
        best = 1000, 0
        for s in blocks:
            split = defaultdict(list)
            for v in states:
                split[(v & s).bit_count()].append(v)
            if len(split) > 1:
                val = s.bit_count() + max(solve(tuple(g), budget-1)[0] for g in split.values())
                best = min(best, (val, s))
        return best

    for d in range(n+1):
        value = solve(root, d)[0]
        if value < 1000:
            break
    logs = []
    for missing in root:
        path = []
        states = root
        while len(states) > 1:
            s = solve(states, d-len(path))[1]
            path.append(s)
            states = tuple(x for x in states if (x & s).bit_count() == (missing & s).bit_count())
        assert states == (missing,)
        logs.append([missing, path])
    assert max(len(path) for _, path in logs) == d
    assert max(sum(s.bit_count() for s in path) for _, path in logs) == value
    return dict(missing=k, depth=d, labels=value, resets=max(d-1, 0), paths=logs)


def probe(weights, masks, fresh):
    """Check all full-support states and smaller supports by direct ordered updates."""
    m = len(weights)
    seen = set()
    heights = []
    for d in range(1 << m):
        for i, j in combinations(indices(d), 2):
            for i1, j1 in ((i, j), (j, i)):
                start = key = (d, i1, j1)
                answers = [read(weights, key)]
                for s in masks:
                    if fresh:
                        key = start
                    a, prior = key[0], read(weights, key)
                    for h in indices(s):
                        key = attach(key, h, False)
                    p = (s & ~a).bit_count()
                    r = read(weights, key)
                    assert r*3**p == prior*2**p
                    answers.append(r)
                seen.add(tuple(answers))
                heights.append(sum(abs(x).bit_length()+1 for x in answers))
    return dict(answers=len(seen), states=len(heights), bits=max(heights))


def prices(m, strict):
    w, calls = rulers(m, strict)
    sig = [(w[i]-w[j])*2**(k-2)*3**(m-k) for i, j in combinations(range(m), 2)
           for k in range(2, m+1)]
    if strict:
        assert len(set(sig)) == len(sig)
    group = experiment(w)
    return dict(weights=w, visits=calls, span=w[-1]-1, first_bits=max(abs(x).bit_length()+1 for x in sig),
                conflicts=len(sig)-len(set(sig)), adaptive=group["adaptive"][0],
                fixed=group["fixed"][0])


def run(times, inputs):
    results = []
    for m in range(3, 8):
        relaxed, strict = prices(m, False), prices(m, True)
        w = strict["weights"]
        masks = fixed(m)
        reset = probe(w, masks, True)
        same = probe(w, masks, False)
        control_masks = [1 << j for j in range(m-1)] if m >= 4 else []
        stream = probe(w, control_masks, False)
        assert reset["answers"] == stream["answers"] == stream["states"]
        assert strict["adaptive"] == m-3 and strict["fixed"] == len(control_masks)
        results.append(dict(m=m, relaxed=relaxed, joint=joint_price(m), strict=strict, masks=masks, reset=reset,
                            labels=sum(s.bit_count() for s in masks), resets=max(len(masks)-1, 0),
                            same=same, stream=stream, adaptive=[adaptive(m-2, k) for k in range(m-1)]))
    return dict(rows=results, direct=replay(results[2]["strict"]["weights"]), matrices=control())
