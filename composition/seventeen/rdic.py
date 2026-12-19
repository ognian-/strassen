"""Chart-guided dual selection, and the cost of isolated union panels."""

import json
from collections import Counter
from functools import lru_cache
from statistics import median
from time import perf_counter
from random import Random
from ..sixteen.rdic import XIV, XIII, ARCHIVE, HOLD, u, prev, basis, indices, affine, minimum
from ..fifteen.rdic import decision


def study(r, source, loops):
    level = r["level"]
    axes = (*u.BASES, r["base"])
    pool = source["library"] + r["trained"]
    functions = basis(c["functional"] for c in pool)
    obs = {b: u.observe(loops, b) for b in (*axes, 53, 58, *range(68, 100))}
    width = len(loops)

    @lru_cache(None)
    def single(k, deleted):
        a = {(k, j): v for j, v in enumerate(obs[k]) if j != deleted}
        return a, u.flags(u.reduce_flags(list(a.values()), depth=level))[-1]

    def trial(m, drop, b):
        chosen = [axes[i] for i in indices(m)] + [b]
        parts = [single(k, drop[1] if drop and drop[0] == k else None) for k in chosen]
        rows = {k: v for p, _ in parts for k, v in p.items()}
        sep = basis(v for _, g in parts for v in g)
        joint = u.flags(u.reduce_flags(list(rows.values()), depth=level))[-1]
        return rows, sep, joint

    def applies(c, rows, sep):
        return all(obs[k][i] in rows.values() for k, i in c["rows"]) and prev.outside(
            sep, c["functional"]
        )

    proofs = []
    fitted = []
    results = []
    train = []
    for b in [53, 58, *range(68, 100)]:
        misses = []
        tally = Counter()
        for m, k, drop, *_ in r["cases"]:
            if k != HOLD[0]:
                continue
            rows, sep, joint = trial(m, drop, b)
            tally["cases"] += 1
            gap = len(joint) - len(sep)
            if not gap:
                continue
            tally["positive"] += 1
            s = basis(sep + functions)
            loss = len(basis(joint + functions)) - len(s)
            if loss < gap:
                continue
            if gap != 1:
                raise ArithmeticError("higher gap")
            f = next(v for v in joint if prev.outside(s, v))
            misses.append((m, drop, s, f))
            tally["outside"] += 1
            tally["frozen"] += not prev.outside(basis(s + fitted), f)
            if b == 58 and not any(applies(c, rows, sep) for c in proofs):
                c = prev.small(rows, width, level, sep)
                p = 1 << (c["arrival"] - 1)
                for j in range(width):
                    x = sum(rows[key][j] * y for key, y in zip(c["rows"], c["dual"], strict=True))
                    if (x - p * (c["functional"] >> j & 1)) % (2 * p):
                        raise ArithmeticError("dual")
                proofs.append(c)
            tally["direct"] += any(applies(c, rows, sep) for c in proofs)
        if b == 58:
            cover = [[] for c in proofs]
            for i, (m, drop, *_) in enumerate(misses):
                rows, sep, _ = trial(m, drop, b)
                for h, c in enumerate(proofs):
                    if applies(c, rows, sep):
                        cover[h].append(i)
            chosen = minimum(cover, len(misses))
            cases = [(m, drop) for m, drop, *_ in misses]
        # Fit one extra generator by intersecting only the failed affine tests.
        constraints = []
        learned = []
        g = 0
        for m, drop, s, f in misses:
            if not prev.outside(s, g ^ f):
                continue
            constraints.append((s, f))
            w = affine(constraints, width)
            learned.append([m, drop, w])
            if not w:
                g = None
                break
            g = w[1]
        if misses:
            if b < 68:
                if not g:
                    raise ArithmeticError("training")
                fitted.append(g)
                train.extend(constraints)
            if g:
                tally["first"] = sum(
                    not prev.outside(s, learned[0][2][1] ^ f) for _, _, s, f in misses
                )
                if any(prev.outside(s, g ^ f) for _, _, s, f in misses):
                    raise ArithmeticError("generator")
        results.append(dict(base=b, tally=tally, updates=learned))
    return dict(
        level=level,
        proofs=proofs,
        cover=cover,
        minimum=chosen,
        cases=cases,
        fitted=fitted,
        meeting=affine(train, width),
        results=results,
    )


def portable(result, r, loops, certificates):
    """Test one library across levels and bound any single fixed-support proof."""
    axes = (*u.BASES, r["base"])
    obs = {b: u.observe(loops, b) for b in (*axes, 58)}
    depth = result["level"]
    available = []
    separate = []
    cover = [[] for _ in certificates]
    for j, (m, drop) in enumerate(result["cases"]):
        parts = [
            [v for i, v in enumerate(obs[b]) if [b, i] != drop]
            for b in [*(axes[i] for i in indices(m)), 58]
        ]
        rows = set(sum(parts, []))
        sep = basis(z for part in parts for z in u.flags(u.reduce_flags(part, depth=depth))[-1])
        available.append(rows)
        separate.append(sep)
        for k, c in enumerate(certificates):
            if all(obs[b][i] in rows for b, i in c["rows"]) and prev.outside(sep, c["functional"]):
                cover[k].append(j)
    common = set.intersection(*available)
    joint = u.flags(u.reduce_flags(sorted(common), depth=depth))[-1]
    blocked = sum(len(basis(s + joint)) == len(s) for s in separate)
    if not blocked or len(minimum(cover, len(separate))) != 2:
        raise ArithmeticError("fixed support")
    return dict(common=len(common), rank=len(joint), blocked=blocked, cover=cover)


def run(times, inputs):
    panel = json.loads((XIV / "rdic.json").read_text())
    source = json.loads((XIII / "rdic.json").read_text())
    loops = next(c["loops"] for c in u.charts() if c["centre"] == 3070663)
    jobs = [(r, q) for r, q in zip(panel, source, strict=True) if r["centre"] == 3070663]
    results = [study(r, q, loops) for r, q in jobs]
    for (r, _), result in zip(jobs, results, strict=True):
        result["portable"] = portable(result, r, loops, results[0]["proofs"])
    return results


def acquire(panel, loops):
    depth = panel["level"]
    obs = [u.observe(loops, b) for b in (*u.BASES, *panel["extra"])]
    flags = [u.reduce_flags([], depth=depth)]
    for rows in obs:
        flags.extend([u.reduce_flags(rows, v, depth=depth) for v in flags])
    joint = [u.flags(v)[-1] for v in flags]
    gaps = [0]
    for m in range(1, 256):
        r = len(basis(v for i in indices(m) for v in joint[1 << i]))
        gaps.append((1 << (len(loops) - r)) - (1 << (len(loops) - len(joint[m]))))
    return u.coefficients(gaps)


def union(times, inputs):
    data = json.loads((ARCHIVE / "union.json").read_text())
    loops = {c["centre"]: c["loops"] for c in u.charts()}
    summary = Counter()
    rng = Random(1708)
    peak = Counter()
    metrics = []
    timings = []
    for panel in data["panels"]:
        start = perf_counter()
        terms = acquire(panel, loops[panel["centre"]])
        a = perf_counter()
        neutral = sum(
            1 << j for j in range(8) if all(terms[m] == -terms[m ^ (1 << j)] for m in range(256))
        )
        sparse = [(i, x) for i, x in enumerate(terms) if x and not i & neutral]
        b = perf_counter()
        table = u.zeta(terms)
        c = perf_counter()
        graph = decision([tuple(table)], 8)
        d = perf_counter()
        if neutral != panel["neutral"] or [list(t) for t in sparse] != panel["terms"]:
            raise ArithmeticError("XV")
        nodes, leaves = graph["nodes"], graph["values"]
        root = graph["roots"][0]

        def direct(m):
            if neutral & m:
                return 0
            s = 0
            for i, x in sparse:
                if i & m == i:
                    s += x
            return s

        def tree(m):
            h = root
            while h >= 0:
                i, x, y = nodes[h]
                h = y if m >> i & 1 else x
            return leaves[-h - 1]

        q = rng.sample(range(256), 256)
        truth = [table[m] for m in q]
        steps = 0
        for m in q:
            h = root
            while h >= 0:
                i, x, y = nodes[h]
                h = y if m >> i & 1 else x
                steps += 1
        measures = [[], [], []]
        for j in range(6):
            for i in range(3):
                k = (i + j) % 3
                f = [direct, tree, table.__getitem__][k]
                t = perf_counter()
                for _ in range(8):
                    pred = [f(m) for m in q]
                elapsed = (perf_counter() - t) / 2048
                if pred != truth:
                    raise ArithmeticError("values")
                if j:
                    measures[k].append(elapsed)
        timings.append([a - start, b - a, d - c + c - b, c - b, *map(median, measures)])
        result = dict(
            sparse=1 + 2 * len(sparse),
            tree=3 * len(nodes) + len(leaves) + 1,
            flat=256,
            nodes=len(nodes),
            tests=steps,
            checks=256 + len(sparse) * sum(not m & neutral for m in q),
            width=max(abs(x).bit_length() for x in terms + table),
        )
        summary.update(result)
        peak |= Counter(result)
        metrics.append(result)
    times["panels"] = timings
    times["sum"] = [sum(v) for v in zip(*timings)]
    return dict(panels=metrics, total=summary, peak=peak, shared=len(data["dag"]["nodes"]))
