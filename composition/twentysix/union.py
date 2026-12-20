"""Conditioned insertion bounds and deterministic overlapping controllers."""

from collections import defaultdict
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from time import perf_counter

from ..nine.matrix import build
from ..twentyfive.harmonics import arguments
from ..twentyfive.union import decode, read
from .common import get


def inputs_(rows):
    args = [arguments()[1]]
    for j in [2, 0, 1, *range(3, 24)]:
        row = rows[j]
        v = decode(row["clique"])
        args.append(f"{j} {len(v) // 2} " + " ".join(map(str, v)))
        args.append(str(len(row["extra"])))
        args.extend(f"{p} {m}" for p, m, _ in row["extra"])
        t, groups = partition(row)
        for m, r in enumerate(t):
            args.append(str(r))
            if m == r:
                args.append(
                    " ".join(str(next(g for g in groups[m] if g >> i & 1)) for i in range(12))
                )
    return "\n".join(args) + "\n"


def parse(data):
    lines = iter(data.splitlines())
    for line in lines:
        fields = list(map(int, line.split()))
        rules = list(reversed(list(zip(fields[::2], fields[1::2]))))
        j, trials, count, joins, *claims = map(int, next(lines).split())
        yield (
            j,
            rules,
            dict(
                work=[trials, count, joins],
                automated=list(map(int, next(lines).split())),
                claims=[claims[i : i + 5] for i in range(0, len(claims), 5)],
            ),
        )


def partition(row):
    t, c = read(row)
    groups = {
        m: [sum(1 << j for j, z in c[m].items() if z == y) for y in dict.fromkeys(c[m].values())]
        for m in c
    }
    return t, groups


def menu2(row, t, groups):
    weights = decode(row["clique"])
    affected = [m for m, x in zip(weights[::2], weights[1::2]) if len(groups[t[m]]) > x]
    assert len(affected) == 160
    replaced = {t[m]: [g + 512 if g & 1 else g for g in groups[t[m]] if g != 512] for m in affected}
    new = groups | replaced
    # Each failed transition into an old class gets its own narrower
    # rectangle at that class. Close under all insertions.
    special = defaultdict(set)
    for m, r in enumerate(t):
        if r not in replaced:
            continue
        for j in range(14):
            z = t[m | 1 << j]
            if any(all(g & ~v for v in new[z]) for g in replaced[r]):
                special[z].add(m | 1 << j)
    while True:
        old = sum(map(len, special.values()))
        for r in list(special):
            for m in list(special[r]):
                for i in range(14):
                    x = m | 1 << i
                    if all(639 & ~g for g in new[t[x]]):
                        special[t[x]].add(x)
        if sum(map(len, special.values())) == old:
            break
    return replaced, [[r, 639, sorted(v)] for r, v in sorted(special.items())]


def unpack(data, groups):
    it = iter(data)
    plans = next(it)
    changes = {}
    special = []
    used = []
    while (i := next(it)) != -1:
        j, p, gain, n = (next(it) for _ in range(4))
        for _ in range(n):
            r = next(it)
            colors = changes.get(r, groups[r])
            a, b = (next(g for g in colors if g >> k & 1) for k in (i, j))
            if a == b:
                raise ArithmeticError("overlap")
            changes[r] = sorted([g for g in colors if g not in (a, b)] + [a | b])
        h = next(it)
        for _ in range(h):
            r, g, m = (next(it) for _ in range(3))
            special.append([r, g, [next(it) for i in range(m)]])
        used.append([i, j, p, gain, n, h])
    assert next(it) == sum(x[3] for x in used) and next(it, None) is None
    return [plans, used], changes, special


def verify(t, groups, special, rules):
    states = defaultdict(list)
    fibres = defaultdict(list)
    for i, r in enumerate(t):
        fibres[r].append(i)
    for r, gs in groups.items():
        assert sum(gs) == 4095 and sum(g.bit_count() for g in gs) == 12
        for g in gs:
            states[r].append((g, None))
    for r, g, s in special:
        assert all(t[m] == r for m in s)
        states[r].append((g, set(s)))
    count = 0
    for m, r in enumerate(t):
        for j in range(14):
            assert t[m | 1 << j] == t[r | 1 << j]
    for r, rectangles in states.items():
        for g, S in rectangles:
            count += 1
            X = fibres[r] if S is None else S
            left = right = 0
            for m in X:
                a, b = rules[m]
                for i in range(12):
                    if g >> i & 1:
                        left |= a >> (2 * i) & 3
                        right |= b >> (2 * i) & 3
            if left & right:
                raise ArithmeticError(("outputs", r, g, S, left, right))
            for i in range(14):
                b = 1 << i
                if not any(
                    not (g & ~v) and (Y is None or all(m | b in Y for m in X))
                    for v, Y in states[t[r | b]]
                ):
                    raise ArithmeticError(("transition", r, g, b))
    return count


def run(times, inputs):
    started = perf_counter()
    rows = get("union")["rows"]
    with TemporaryDirectory() as folder:
        raw = check_output(
            [build(folder, "union", Path(__file__).parent)], input=inputs_(rows), text=True
        )
    times["obstructions"] = perf_counter() - started
    started = perf_counter()
    results = []
    for j, rules, record in parse(raw):
        row = rows[j]
        t, groups = partition(row)
        assert verify(t, groups, [], rules) == row["upper"]
        method, changes, extra = unpack(record.pop("automated"), groups)
        if j == 2:
            simple, sinks = menu2(row, t, groups)
            record["automatic"] = [method, verify(t, groups | changes, extra, rules)]
            method, changes, extra = (
                [method[0], [[9, 0, -1, len(simple) - len(sinks), len(simple), len(sinks)]]],
                simple,
                sinks,
            )
        upper = verify(t, groups | changes, extra, rules)
        lower = row["lower"] + len(record["claims"])
        assert lower <= upper <= row["upper"]
        results.append(
            dict(
                menu=j,
                lower=lower,
                upper=upper,
                method=method,
                changes=sorted(changes.items()),
                extra=extra,
                **record,
            )
        )
    results.sort(key=lambda t: t["menu"])
    times["validate"] = perf_counter() - started
    return dict(
        rows=results,
        old=[sum(r[k] for r in rows) for k in ("lower", "upper")],
        bounds=[sum(r[k] for r in results) for k in ("lower", "upper")],
    )
