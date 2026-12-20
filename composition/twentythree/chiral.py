"""Count observations after appending blocks of signed-current labels."""

from collections import Counter, defaultdict
from functools import cache
from itertools import combinations
from time import perf_counter

from ..twentytwo import chiral as c


def fibres(w):
    g = defaultdict(list)
    for d in range(256):
        for i, j in combinations(c.indices(d), 2):
            key = d, j, i
            g[c.read(w, key)].append(key)
    assert sum(map(len, g.values())) == 1792
    assert all(len({key[0] for key in vals}) == len(vals) for vals in g.values())
    return g


def runs(w, epochs):
    """Simulate both orientations and the literal order within epochs."""
    hist = Counter()
    seen = set()
    for vals in fibres(w).values():
        for d, i, j in vals:
            for a, b in [(i, j), (j, i)]:
                sig = [c.read(w, (d, a, b))]
                for masks in epochs:
                    key = (d, a, b)
                    for mask in masks:
                        for h in c.indices(mask):
                            key = c.attach(key, h, 0)
                        sig.append(c.read(w, key))
                hist[sum(1 + v.bit_length() for v in sig)] += 1
                seen.add(tuple(sig))
    return dict(
        blocks=epochs,
        depth=sum(map(len, epochs)),
        resets=len(epochs) - 1,
        labels=sum(x.bit_count() for masks in epochs for x in masks),
        bits=sorted(hist.items()),
        answers=len(seen),
    )


def tree_solver():
    """Exhaustive count tree at fixed depth and reset caps. Minimize worst labels."""

    @cache
    def solve(states, used, depth, resets):
        if len(states) < 2:
            return 0, -1, False
        bad = (100, 0, False)
        if not depth:
            return bad
        # Labels constant across this node can only add known offsets.
        live = 0
        for s in states:
            live |= s ^ states[0]
        used &= live
        if not resets and any((x ^ y) & ~used == 0 for x, y in combinations(states, 2)):
            return bad
        if len(states) > (live.bit_count() + 1) ** depth:
            return bad
        best = bad
        for mask in range(1, 256):
            if mask & ~live or mask.bit_count() >= best[0]:
                continue
            reset = bool(mask & used)
            if reset and not resets:
                continue
            # A disjoint reset can be delayed until the first overlap.
            split = defaultdict(list)
            for s in states:
                split[(s & mask).bit_count()].append(s)
            if len(split) == 1 or (depth == 1 and len(split) < len(states)):
                continue
            used2 = mask if reset else used | mask
            left = resets - reset
            if left >= depth - 1:
                # All future masks can be reset. Canonicalize this subproblem.
                used2, left = 0, depth - 2
            worst = 0
            for group in sorted(split.values(), key=len, reverse=True):
                value = solve(tuple(group), used2, depth - 1, left)[0]
                worst = max(worst, value)
                if mask.bit_count() + worst >= best[0]:
                    break
            else:
                best = (mask.bit_count() + worst, mask, reset)
        return best

    return solve


def canonical(vals):
    pairs = sorted(set((s.bit_count(), a, b) for s, a, b in vals))
    types = [tuple(int(h in (a, b)) for _, a, b in pairs) for h in range(8)]
    labels = sorted(range(8), key=types.__getitem__)
    states = sorted(sum(1 << i for i, h in enumerate(labels) if d >> h & 1) for d, a, b in vals)
    return tuple(states), labels


def adaptive(w):
    groups = defaultdict(list)
    for value, vals in fibres(w).items():
        states, p = canonical(vals)
        groups[states].append([value, p])
    solve = tree_solver()
    report = []
    for states, keys in groups.items():
        caps = [solve(states, 0, 4, r)[0] for r in range(4)]
        assert all(x >= y for x, y in zip(caps, caps[1:]))
        assert caps[2] == caps[3] < 100
        d, r = 4, 2
        paths = []
        for s in states:
            st, used, budget, left, epoch = states, 0, d, r, 0
            path = []
            physical = 0
            while len(st) > 1:
                _, mask, fresh = solve(st, used, budget, left)
                assert mask
                if physical & mask:
                    epoch += 1
                    physical = 0
                assert epoch <= r
                physical |= mask
                path.append([epoch, mask])
                st = tuple(y for y in st if (y & mask).bit_count() == (s & mask).bit_count())
                used = mask if fresh else used | mask
                budget -= 1
                left -= fresh
                if left >= budget:
                    left, used = budget - 1, 0
            assert st == (s,)
            paths.append(path)
        assert max(sum(m.bit_count() for _, m in path) for path in paths) == caps[r]
        # Replay every ordered state against the concrete prices. The initial
        # negative readings have exactly the opposite signs on the same path.
        worst = 0
        for value, p in keys:
            signatures = set()
            for s, path in zip(states, paths):
                support = sum(1 << p[i] for i in c.indices(s))
                v, live, phase = [value], support, 0
                for copy, mask in path:
                    if copy != phase:
                        phase, live = copy, support
                    nxt = live | sum(1 << p[i] for i in c.indices(mask))
                    h = (nxt ^ support).bit_count()
                    assert value * 2**h % 3**h == 0
                    v.append(value * 2**h // 3**h)
                    live = nxt
                worst = max(worst, sum(x.bit_length() + 1 for x in v))
                signatures.add(tuple(v))
            assert len(signatures) == len(states)
        report.append(
            dict(keys=keys, states=states, caps=caps, depth=d, resets=r, paths=paths, bits=worst)
        )
    solve.cache_clear()
    return report


def run(times, inputs):
    begin = perf_counter()
    relaxed = c.prices(8, False)
    strict = c.prices(8, True)
    delayed = c.joint_price(8)
    times["rulers"] = perf_counter() - begin
    begin = perf_counter()
    masks = c.fixed(8)
    assert tuple(masks) == (3, 5, 24, 40, 78)
    times["fixed"] = perf_counter() - begin
    rows = []
    for data in (relaxed, delayed, strict):
        w = data["weights"]
        single = c.experiment(w)["fixed"][1]
        cases = [
            [[1 << j for j in c.indices(single)]],
            [[3, 12, 48], [6, 24, 96]],
            [[3, 24], [5, 40], [78]],
            [[mask] for mask in masks],
            [masks],
            [[255], [3, 24], [5, 40], [78]],
        ]
        plans = [runs(w, epochs) for epochs in cases]
        assert plans[0]["answers"] == plans[-1]["answers"] == 3584
        if data != relaxed:
            assert all(p["answers"] == 3584 for p in plans[:4])
        rows.append(dict(data=data, plans=plans))
    begin = perf_counter()
    known = [c.adaptive(6, k) for k in range(7)]
    trees = adaptive(delayed["weights"])
    times["adaptive"] = perf_counter() - begin
    begin = perf_counter()
    seven = c.joint_price(7)
    by_matrix = [c.replay(w) for w in (seven["weights"], delayed["weights"])]
    times["matrices"] = perf_counter() - begin
    begin = perf_counter()
    bits = [response_bits(t["weights"]) for t in (delayed, strict)]
    times["response"] = perf_counter() - begin
    return dict(
        rows=rows,
        seven=seven,
        direct=by_matrix,
        controls=c.control(),
        known=known,
        adaptive=trees,
        response=bits,
    )


def response_bits(w):
    """Minimax response bits for one fixed template and two resets."""
    from itertools import permutations

    # All additional ambiguity at unequal support sizes, after the balanced
    # differences covered by the fixed template and every relabelling.
    diffs = sorted(
        {
            (a, b)
            for vals in fibres(w).values()
            for (a, _, _), (b, _, _) in combinations(vals, 2)
            if a.bit_count() != b.bit_count()
        }
    )
    detect = [
        sum(
            1 << i for i, (a, b) in enumerate(diffs) if (m & ~a).bit_count() != (m & ~b).bit_count()
        )
        for m in range(256)
    ]
    full = (1 << len(diffs)) - 1
    # For each ordered initial pair, every reading decreases weakly in
    # absolute value as the initial support grows. The two orientations tie.
    pairs = sorted(combinations(range(8), 2), key=lambda p: w[p[0]] - w[p[1]])
    costs = []
    for i, j in pairs:
        d = 1 << i | 1 << j
        costs.append([c.read(w, (d | m, i, j)).bit_length() + 1 for m in range(256)])
    seen = set()
    best = (1000, ())
    counts = Counter()
    for p in permutations(range(8)):
        a, b, d, e, f, g, h, _ = (1 << i for i in p)
        last = b | d | e | h
        for r, s in ((f, g), (g, f)):
            for u in ((a | b, e | r), (e | r, a | b)):
                for v in ((a | d, e | s), (e | s, a | d)):
                    y, z = sorted((u, v))
                    key = (y, z, last)
                    if key in seen:
                        continue
                    seen.add(key)
                    if (
                        detect[y[0]] | detect[y[1]] | detect[z[0]] | detect[z[1]] | detect[last]
                        != full
                    ):
                        continue
                    m, n = y[0] | y[1], z[0] | z[1]
                    value = max(t[0] + t[y[0]] + t[m] + t[z[0]] + t[n] + t[last] for t in costs)
                    counts[value] += 1
                    best = min(best, (value, key))
    x, y, z = best[1]
    result = runs(w, [x, y, [z]])
    assert result["answers"] == 3584 and result["bits"][-1][0] == best[0]
    return dict(ordered=len(seen), histogram=sorted(counts.items()), best=result)
