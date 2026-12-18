"""One extra signed sum or two complete centres on the same binary tree."""

import json
import subprocess
from collections import Counter, defaultdict
from itertools import combinations
from pathlib import Path
from tempfile import TemporaryDirectory

from .. import parsimony as p
from ..campaign7 import ARCHIVE
from ..seven.geometry import placements
from ..seven.trees import Program, label, normalize, shapes
from ..six.steiner import tree


def configurations():
    for index, s in enumerate(shapes(8)):
        t = label(s)
        clades = p.clades(t)
        for a, b in combinations(clades[:-1], 2):
            if a & b or (a | b) == 255:
                continue
            for sign in (1, -1):
                if sign == 1 and (a | b) in clades:
                    continue
                yield index, 0, (a, b, sign)
        for y in range(1, 128):
            yield index, y, None


def describe(config):
    index, y, patch = config
    masks = p.clades(label(shapes(8)[index]))
    moves = [(m, 0) for m in masks[:-1]]
    if patch:
        a, b, sign = patch
        moves.append((a | b, b if sign < 0 else 0))
        return 9, moves
    extra = [(m, m & y) for m in masks[:-1] if m & y not in (0, m)]
    return 10 + len(extra), moves + extra


def panel(config):
    index, y, patch = config
    return index in (0, 10, 22) and (
        y in (1, 5, 7, 17) or patch in ((1, 2, -1), (1, 16, -1), (2, 8, -1), (1, 16, 1))
    )


def data(configs, ps):
    for ts, _ in ps:
        yield " ".join(map(str, ts))
    for j, c in enumerate(configs):
        build, moves = describe(c)
        yield " ".join(
            map(str, [j, c[1], build, int(panel(c)), len(moves), *(x for m in moves for x in m)])
        )


def graph(config):
    _, y, _ = config
    g = [{} for _ in range(128)]
    for m, pattern in describe(config)[1]:
        for x in range(128):
            if x & m in (pattern, pattern ^ m):
                v = normalize(8, x ^ m)
                a, b = (0 if t == y else t for t in (x, v))
                if a != b:
                    g[a][b] = (x, v, m, pattern)
    return g


def order_for(ts):
    z = min(ts)
    code = tuple(sorted(x ^ z for x in ts))
    return p.spaces(8)[code], z


def schedule(config, ts):
    """Replay the stipulated setup and also count the live slice."""
    index, y, patch = config
    g = graph(config)
    order, z = order_for(ts)
    targets = tuple(sorted(set(ts) - {0, y}))
    moves = tree(g, targets)
    return emit(label(shapes(8)[index]), order, z, y, patch, moves, describe(config)[0])


def emit(t, order, z, y, patch, moves, expected, *, centres=None):
    n = len(order)
    prog = Program(n)
    wires = {}

    def make(t, neg):
        if isinstance(t, int):
            m = 1 << t
            wires[m, 0] = (order[t] + 1) * (-1 if z & m else 1)
        else:
            a, b = [make(u, neg) for u in t]
            m = a | b
            if (m, m & neg) not in wires:
                wires[m, m & neg] = prog.add(wires[a, a & neg], wires[b, b & neg])
        wires[m, m ^ (m & neg)] = -wires[m, m & neg]
        return m

    roots = {}
    for neg in centres if centres is not None else ((0, y) if y else (0,)):
        make(t, neg)
        roots[neg] = prog.scale(wires[(1 << n) - 1, neg], -1)
    if patch:
        a, b, sgn = patch
        m = a | b
        pat = b if sgn < 0 else 0
        wires[m, pat] = prog.add(wires[a, 0], sgn * wires[b, 0])
        wires[m, m ^ pat] = -wires[m, pat]
    build = len(prog.ops)
    if build != expected:
        raise ArithmeticError("setup")
    for _, _, (x, v, m, pat) in moves:
        if v in roots or x & m not in (pat, m ^ pat) or normalize(n, x ^ m) != v:
            raise ArithmeticError("edge")
        val = prog.add(roots[x], -wires[m, x & m])
        roots[v] = val if x ^ m == v else -val
    prog.outputs = []
    for r in p.rows(n, order):
        a = r ^ z
        m = normalize(n, a)
        prog.outputs.append(prog.scale(roots[m] if a == m else -roots[m], 1))
    prog.check()
    live = set(map(abs, prog.outputs))
    for j in reversed(range(len(prog.ops))):
        if j + n + 1 in live:
            live.update(abs(x) for x in prog.ops[j][:2] if x)
    return dict(
        order=order,
        z=z,
        dead=n + len(prog.ops) - len(live),
        build=build,
        moves=moves,
        core=build + len(moves),
        ops=prog.ops,
        outputs=prog.outputs,
    )


def records(config, ps, prices):
    # The second source has been merged into zero. Keep original state labels.
    from collections import deque

    g = graph(config)
    d = []
    for i in range(128):
        r = [128] * 128
        r[i] = 0
        q = deque([i])
        while q:
            v = q.popleft()
            for u in g[v]:
                if r[u] == 128:
                    r[u] = 1 + r[v]
                    q.append(u)
        d.append(r)
    first = sorted(g[0])
    signatures = [
        sum((d[0][x] == 1 + d[j][x]) << a for a, j in enumerate(first)) for x in range(128)
    ]
    for (ts, ordered), cost in zip(ps, prices, strict=True):
        targets = [x if x != config[1] else 0 for x in ordered]
        ds = tuple(d[0][x] for x in targets)
        rows = [signatures[x] for x in targets]
        degrees = tuple(x.bit_count() for x in rows)
        loads = tuple(sum((r >> i) & 1 for r in rows) for i in range(len(first)))
        gram = sum((a & b).bit_count() ** 2 for a in rows for b in rows)
        near = sum(
            min(d[0][x], min(d[x][y] for j, y in enumerate(targets) if i != j))
            for i, x in enumerate(targets)
        )
        yield ds, degrees, loads, (cost, near, -gram)


def compare(config, ps, prices):
    groups = defaultdict(list)
    for ds, degrees, loads, obs in records(config, ps, prices):
        groups["sorted", tuple(sorted(zip(ds, degrees))), tuple(sorted(loads))].append(obs)
        groups["labelled", ds, degrees, loads].append(obs)
    counts = Counter()
    for key, values in groups.items():
        name = key[0]
        for x, y in combinations(values, 2):
            counts[name] += 1
            if x[0] == y[0]:
                continue
            for i, score in ((1, "near"), (2, "gram")):
                v = (x[0] - y[0]) * (x[i] - y[i])
                counts[
                    name + "_" + score + ("_win" if v > 0 else "_loss" if v < 0 else "_tie")
                ] += 1
    return counts


def parse(out, configs, ps):
    saved = json.loads((ARCHIVE / "trees.json").read_text())
    hist = defaultdict(Counter)
    samples = []
    matches = Counter()
    lines = out.splitlines()
    if len(lines) != len(configs):
        raise ArithmeticError("threshold hit or incomplete census")
    for j, (line, c) in enumerate(zip(lines, configs)):
        key, tie, *row = map(int, line.split())
        if key != j or tie or sum(row[:5]) != 480 or row[4]:
            raise ArithmeticError(("at most 20", c))
        group = "double" if c[1] else "patch"
        hist[group, c[0]].update(dict(zip(("terminals", "tour", "median", "connected"), row[:4])))
        if panel(c):
            prices = row[5:]
            result = compare(c, ps, prices)
            matches.update(result)
            changes = Counter(
                price - 8 - v
                for price, v in zip(prices, saved[c[0]]["placement_prices"], strict=True)
            )
            i = min(
                range(480),
                key=lambda j: (prices[j], prices[j] - saved[c[0]]["placement_prices"][j]),
            )
            replay = schedule(c, ps[i][0])
            if replay["core"] != prices[i]:
                raise ArithmeticError("traceback")
            entry = dict(config=c, prices=prices, changes=changes, matches=result, best=replay)
            if min(changes) < 0:
                where = next(
                    k for k, v in enumerate(prices) if v < 8 + saved[c[0]]["placement_prices"][k]
                )
                entry["saving"] = schedule(c, ps[where][0])
                if entry["saving"]["core"] != prices[where] or entry["saving"]["dead"]:
                    raise ArithmeticError("unused patch")
            samples.append(entry)
    return dict(
        configurations=len(configs),
        counts=[(k, i, h) for (k, i), h in sorted(hist.items())],
        samples=samples,
        matches=matches,
    )


def run():
    configs = list(configurations())
    ps = list(placements())
    with TemporaryDirectory() as d:
        exe = Path(d) / "legal"
        subprocess.run(
            ["g++", "-O3", "-std=c++17", Path(__file__).with_suffix(".cpp"), "-o", exe], check=True
        )
        out = subprocess.check_output([exe], input="\n".join(data(configs, ps)) + "\n", text=True)
    return parse(out, configs, ps)
