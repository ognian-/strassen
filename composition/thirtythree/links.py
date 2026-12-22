"""Full capped ideal complexes, with signed Walsh and periodic controls."""

from itertools import combinations
from collections import Counter
from ..thirtytwo.walsh import w
from .common import get


def assess(ops, need, cap, barrier, marks):
    # Bits are indexed by physical names. Dependencies for readiness
    # include artificial edges, which do not themselves keep a value live.
    full = sum(1 << j for j in ops)
    deps = {j: sum(1 << v for v in set(map(abs, p)) if v) for j, p in ops.items()}

    def live(s):
        k = need
        for j, c in deps.items():
            if not s >> j & 1:
                k |= c
        return (k & ~(full ^ s)).bit_count()

    prefix = {0: ()}
    paths = {0: {(): 1}}
    edges = {}
    for s in sorted(
        [
            sum(1 << j for j in g)
            for k in range(len(ops) + 1)
            for g in combinations(ops, k)
        ]
    ):
        if s not in prefix:
            continue
        edges[s] = []
        for j, c in deps.items():
            if (s >> j) & 1 or (c | barrier.get(j, 0)) & (full ^ s):
                continue
            u = s | (1 << j)
            if live(u) > cap:
                continue
            prefix.setdefault(u, prefix[s] + (j,))
            edges[s].append(u)
            d = paths.setdefault(u, Counter())
            for stamp, n in paths[s].items():
                key = stamp + ((j, u.bit_count()),) if j in marks else stamp
                d[key] += n
    finish = {full: ()}
    for s in sorted(prefix, reverse=True):
        for u in edges[s]:
            if u in finish:
                finish[s] = ((u ^ s).bit_length() - 1,) + finish[u]
                break
    assert 0 in finish
    counts = Counter()
    witness = None
    for s in sorted(finish, key=int.bit_count):
        bits = [1 << j for j in ops if s ^ (1 << j) in finish]
        cubes = {0}
        for size in range(1, len(bits) + 1):
            for g in combinations(bits, size):
                h = sum(g)
                if any(h ^ b not in cubes for b in g):
                    continue
                kind = "out" if not s & h else "in" if s & h == h else "mixed"
                if s ^ h in finish:
                    cubes.add(h)
                    counts[f"{kind}{size}"] += 1
                elif size >= 3:
                    counts[f"missing_{kind}{size}"] += 1
                    if witness is None or (size, len(prefix[s])) < (
                        len(witness[1]),
                        len(witness[0]),
                    ):
                        witness = [
                            prefix[s],
                            g,
                            live(s ^ h),
                            s ^ h in prefix,
                            [[prefix[s ^ h ^ b], finish[s ^ h ^ b]] for b in g],
                        ]
    stamps = Counter()
    for k, n in paths[full].items():
        stamps[tuple(v for _, v in sorted(k))] += n
    return dict(
        reached=len(prefix),
        viable=len(finish),
        links=counts,
        defect=witness,
        stamps=sorted(stamps.items()),
        order=finish[0],
        cap=cap,
    )


def periodic():
    rows = []
    for n, edges in [(2, []), (2, [(0, 1)]), (3, [(0, 1)]), (3, [(0, 1), (0, 2)])]:
        adj = {(i, j) for a, b in edges for i in [a, -a - 1] for j in [b, -b - 1]}
        adj |= {(j, i) for i, j in adj}

        def cliques(k):
            return sum(
                all((i, j) in adj for i, j in combinations(g, 2))
                for g in combinations(range(-n, n), k)
            )

        rows.append(
            [
                n,
                edges,
                [cliques(i) for i in (1, 2, 3)],
                [j for j in range(n) if sum(a == j for a, b in adj) == 2 * (n - 1)],
            ]
        )
    return rows


def run(times, inputs):
    toy = dict(
        enumerate(
            [(1, 2), (1, -2), (1, 2), (3, 4), (19, 20), (21, 22), (1, 23), (2, 24)], 19
        )
    )
    control = [
        assess(toy, 3 << 25, c, b, [19, 20, 21])
        for b in ({21: 1 << 22}, {})
        for c in (6, 7)
    ]
    assert control[2]["defect"] and not control[3]["defect"]
    jobs = []
    examples = list(w.examples())
    for i, arch in zip([1, 3], get("walsh")):
        r = examples[i]
        suffix = arch["suffix"]
        t = r["mixed"][-3]
        tail = {u: r["ops"][u - 17][:2] for u in suffix}
        candidates = [j for j, d in tail.items() if max(map(abs, d)) <= 16]

        def safe(g):
            def args(h):
                return {abs(v) for j in h for v in tail[j] if v}

            return all(
                len(args(p) - args(set(tail) - set(p)) - set(map(abs, r["outputs"])))
                <= len(p)
                for k in (1, 2)
                for p in combinations(g, k)
            )

        def loads(g):
            live = set(map(abs, r["outputs"]))
            result = []
            for j in reversed([*g, *[u for u in suffix if u not in g]]):
                result.append(len(live))
                assert j in live
                live.remove(j)
                live.update(abs(v) for v in tail[j] if v)
            return result[::-1]

        free = next(
            g for g in combinations(candidates, 2) if safe(g) and max(loads(g)) <= 21
        )
        rest = {j: p for j, p in tail.items() if j not in free}
        need = set(map(abs, r["outputs"])) | {
            abs(v) for p in rest.values() for v in p if v
        }
        sample = min(
            arch["rows"], key=lambda x: max(a - b for a, b in zip(x[0], arch["first"]))
        )
        key = sample[2]
        ops = r["ops"][:2] + key + r["ops"][8:]
        z = w.x.Program(16)
        z.ops = ops
        z.outputs = r["outputs"]
        z.check()
        small = {j: ops[j - 17][:2] for j in [*range(17, 25), *free]}
        tests = []
        for barrier in ({j: 255 << 17 for j in free}, {}):
            result = assess(
                small,
                sum(1 << j for j in need if j <= 24 or j in free),
                21,
                barrier,
                range(t, 25),
            )
            result["slack"] = min(
                max(a - b for a, b in zip(row, arch["first"]))
                for row, n in result["stamps"]
            )
            tests.append(result)
        # Releasing both can only add to the live count. Reinsert at
        # their old positions to extend every earlier feasible prefix.
        assert tests[0]["slack"] == tests[1]["slack"] == arch["slack"]
        jobs.append(
            dict(
                id=i,
                free=free,
                tailLoads=loads(free),
                proof=sorted(need),
                sample=sample[:4],
                tests=tests,
            )
        )
    return dict(toy=control, periodic=periodic(), walsh=jobs)
