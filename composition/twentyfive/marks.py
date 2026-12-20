"""Simultaneous signed feasibility and price under block count questions."""

import json
from collections import Counter, defaultdict
from functools import cache
from itertools import combinations, product
from pathlib import Path
from subprocess import run as invoke
from tempfile import TemporaryDirectory
from time import perf_counter

from ..campaign22 import ARCHIVE as PRIOR
from ..campaign24 import ARCHIVE
from ..geometry import indices
from ..twentyfour import marks as old


def maximal(collection):
    answer = []
    for mask in sorted(set(collection), key=lambda x: (-x.bit_count(), x)):
        if mask and not any((t & mask) == mask for t in answer):
            answer.append(mask)
    return tuple(answer)


def blocks(claims):
    # A branch may terminate iff one signed recipe and one quoted price
    # serve every possibility. Failure itself is represented by one bit.
    g = defaultdict(list)
    for i, (p, available, _) in enumerate(claims):
        g[p].append((i, available))
    result = []
    for states in g.values():
        all_options = 0
        for i, v in states:
            all_options |= v
        groups = [(all_options, 0)]
        for i, v in states:
            parts = []
            for pool, mask in groups:
                if pool & v:
                    parts.append((pool & v, mask | 1 << i))
                if pool & ~v:
                    parts.append((pool & ~v, mask))
            groups = parts
        result.extend(mask for pool, mask in groups)
    return maximal(result)


def problem(panel, ids, asks, base, one, optimizer=False):
    masks = panel["masks"]
    M = [sum(1 << j for j, h in enumerate(asks) if masks[i] >> h & 1) for i in ids]
    assert len(set(M)) == len(M)
    single = [1 << i for i in range(len(panel["labels"]))]
    compress = cache(blocks)

    @cache
    def task(tag):
        def claim(i):
            p, feasible, cheapest = one(masks[i] & (base ^ tag))[0]
            return (p, cheapest if optimizer else feasible, cheapest)

        return compress(tuple(claim(i) for i in ids))

    @cache
    def intersect(a, b):
        if a == b:
            return a
        return maximal(x & y for x in a for y in b)

    history = [intersect(task(x), task(x ^ y)) for x, y in product(single, repeat=2)]
    early = Counter(history)
    late = ((1 << len(M)) - 1,)
    for h in early:
        late = intersect(late, h)
        if all(v.bit_count() == 1 for v in late):
            break
    return M, late, early, history


def collisions():
    from .witness import tower

    witnesses = json.loads((ARCHIVE / "witness.json").read_text())
    out = Counter()
    full = Counter()
    for r in witnesses["logs"]:
        A, B = [[q // r["content"] for q in r[k]] for k in ("left", "right")]
        for cap, same, details, menu, amplitudes, transfer in r["checks"][1]:
            if transfer[1]:
                pair = tuple(map(tuple, transfer[1]))
                out[pair] += 1
                rows = tower(r["a"], r["b"], r["j"], cap)
                for x, y in combinations(rows, 2):
                    if same and (x[0] != x[1] or y[0] != y[1]):
                        continue
                    if rows[x] == rows[y]:
                        continue
                    if all(
                        (a * (x[0] - y[0]) + b * (x[1] - y[1])) % 6**cap == 0 for a, b in zip(A, B)
                    ):
                        full[x, y] += 1
    assert sum(out.values()) == 48
    assert set(out) <= set(full)
    return sorted(out.items()), sorted(full.items())


def compatible_histories(probes, panel, identities, asks, base, one, optimizer=False):
    # The replies themselves must agree across the indistinguishable histories.
    summary = []
    for digits, count in probes:
        images = []
        for i, j in digits:
            u = 1 << asks[i]
            images.append((u, u ^ (1 << asks[j])))
        incompatible = cost_only = 0
        first = None
        for h in identities:
            mask = panel["masks"][h]
            for x, y in zip(*images):
                a, f, u = one((base ^ x) & mask)[0]
                b, g, v = one((base ^ y) & mask)[0]
                if a != b or not f & g or (optimizer and not u & v):
                    incompatible += 1
                    cost_only += a != b and bool(f & g)
                    if first is None or (a == b and first[3] != first[4]):
                        first = [h, x, y, a, b, bool(f & g), bool(u & v)]
        summary.append([incompatible, cost_only, first])
    return summary


def prepare(optimizer):
    controls = json.loads((ARCHIVE / "marks.json").read_text())
    before = iter(controls["cases"])
    rows = json.loads((PRIOR / "marks.json").read_text())["cases"]
    problems = []
    raw = []
    probes, ambiguous = collisions()
    total = [[0, 0, None] for p in ambiguous]
    denominator = 0
    rejected = []
    for r in rows:
        signed, stats, _, mat = old.local_signs(r)
        assert signed == r["valid"]
        for i, (profile, answer) in enumerate(mat):
            if answer is None:
                assert all(a.count(0) == b.count(0) for a, b in profile)
                rejected.append([r["t"], i, profile])
        for h, panel in enumerate(r["panels"]):
            control = next(before)
            assert control["t"] == r["t"] and control["menu"] == h
            labels = panel["labels"]
            asks = [labels.index(x) for x in panel["order"]]
            known = sum(1 << j for j in asks)
            base, one = old.options(panel, r, signed)
            for side, n, late_binary, mid_binary, early_binary, unique in control["rows"]:
                ids = tuple(i for i, v in enumerate(panel["masks"]) if v & ~known == side)
                assert n == len(ids)
                M, late, early, history = problem(panel, ids, asks, base, one, optimizer)
                goals = list(dict.fromkeys([late, *early]))
                raw.append(" ".join(map(str, [n, len(asks), len(goals), *M])))
                for goal in goals:
                    assert max(goal) < 1 << 81
                    words = [len(goal)]
                    for v in goal:
                        words.extend([v % (1 << 64), v >> 64])
                    raw.append(" ".join(map(str, words)))
                transfers = (
                    compatible_histories(probes, panel, ids, asks, base, one, optimizer)
                    if len(asks) >= 6
                    else []
                )
                if transfers:
                    denominator += 2 * len(ids)
                    for j, (bad, price, case) in enumerate(
                        compatible_histories(ambiguous, panel, ids, asks, base, one, optimizer)
                    ):
                        total[j][0] += bad
                        total[j][1] += price
                        if bad > price and total[j][2] is None:
                            total[j][2] = [r["t"], h, side, case]
                problems.append(
                    (
                        r["t"],
                        h,
                        side,
                        len(asks),
                        M,
                        goals,
                        [early[g] for g in goals],
                        transfers,
                        late_binary[2 + int(optimizer)],
                        early_binary[2 + int(optimizer)],
                    )
                )
    assert len(rejected) == 24 and next(before, None) is None
    return (
        problems,
        probes,
        rejected,
        str(len(problems)) + "\n" + "\n".join(raw) + "\n",
        dict(rows=list(zip(ambiguous, total)), denominator=denominator),
    )


def replay(M, goal, tree, limit):
    it = iter(tree)

    def visit(S, T):
        m = next(it)
        if m == 0:
            assert any(S & ~v == 0 for v in goal)
            return 0, 0, 0
        groups = Counter()
        for i in indices(S):
            groups[(M[i] & m).bit_count()] |= 1 << i
        assert len(groups) >= 2
        fresh = bool(T & m)
        answers = [visit(groups[i], m if fresh else T | m) for i in sorted(groups)]
        depth, resets, labels = map(max, zip(*answers))
        return 1 + depth, resets + fresh, labels + m.bit_count()

    depth, resets, cost = visit((1 << len(M)) - 1, 0)
    assert next(it, None) is None and resets <= limit
    return depth, resets, cost


def run_pass(times, optimizer):
    begin = perf_counter()
    jobs, probes, rejected, source, complete = prepare(optimizer)
    times["prepare"] = perf_counter() - begin
    with TemporaryDirectory() as d:
        exe = Path(d) / "marks"
        begin = perf_counter()
        invoke(
            ["g++", "-std=c++20", "-O3", "-o", str(exe), str(Path(__file__).with_suffix(".cpp"))],
            check=True,
        )
        times["compile"] = perf_counter() - begin
        begin = perf_counter()
        ans = invoke([str(exe)], input=source, text=True, capture_output=True, check=True)
        times["search"] = perf_counter() - begin
    begin = perf_counter()
    result = []
    hist = Counter()
    costs = Counter()
    totals = Counter()
    transitions = Counter()
    output = iter(ans.stdout.splitlines())
    for t, h, side, L, M, goals, masses, transfers, late_binary, early_binary in jobs:
        winners = []
        counts = Counter()
        sample = {}
        for i, (goal, mass) in enumerate(zip(goals, masses)):
            line = iter(map(int, next(output).split()))
            details = []
            for budget in (0, 1, L):
                d, k = next(line), next(line)
                tree = [next(line) for _ in range(k)]
                depth, resets, labels = replay(M, goal, tree, budget)
                assert depth == d
                details.append([d, resets, labels, tree])
            assert next(line, None) is None
            depths = tuple(h[0] for h in details)
            assert depths[2] <= depths[1] <= depths[0]
            if i == 0:
                late = depths
                example = details
            if mass:
                winners.append(depths)
                counts[depths] += mass
                costs[depths] += mass
                sample.setdefault(depths, [goal, details])
        steps, states = map(int, next(output).split())
        early = tuple(map(max, zip(*winners)))
        assert all(y <= x for x, y in zip(late, early))
        assert late[0] <= late_binary and early[0] <= early_binary
        for i in range(3):
            totals["gap" + str(i)] += early[i] < late[i]
        totals.update(
            families=1,
            old_gap=early_binary < late_binary,
            early=sum(masses),
            steps=steps,
            states=states,
        )
        hist[(late, early)] += 1
        transitions[late_binary, early_binary, late[0], late[1], late[2], early[2]] += 1
        entry = dict(
            t=t,
            menu=h,
            side=side,
            n=len(M),
            late=late,
            early=early,
            binary=[late_binary, early_binary],
            histogram=sorted(counts.items()),
            transfers=transfers,
        )
        if len(M) >= 24 or late[0] != late[2] or early[0] != early[2]:
            entry.update(states=M, goal=goals[0], trace=example, examples=sorted(sample.items()))
        result.append(entry)
    assert (optimizer or totals["old_gap"] == 393) and totals["early"] == 515903
    assert next(output, None) is None
    times["verify"] = perf_counter() - begin
    return dict(
        rows=result,
        counts=totals,
        early=sorted(costs.items()),
        hist=sorted(hist.items()),
        transitions=sorted(transitions.items()),
        collision_pairs=probes,
        rejected=rejected,
        complete=complete,
    )


def run(times, inputs):
    a = run_pass(times, False)
    extra = {}
    b = run_pass(extra, True)
    times.update({"optimizer_" + k: v for k, v in extra.items()})
    for x, y in zip(a["rows"], b["rows"], strict=True):
        assert all(x[k] == y[k] for k in ("t", "menu", "side", "n"))
        for key in ("late", "early"):
            assert all(i <= j for i, j in zip(x[key], y[key]))
    return dict(**a, optimizer=b)
