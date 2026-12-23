"""Redirect one of the newly installed first transitions, then any older arc."""

from collections import Counter

from ..fortyeight.fold import BITS, ORDERS, hit, intersections, past, replay, simulate


def requirements(H, S, k, t):
    # All prefixes avoiding the pending arc must still be legal. A
    # destination must accept the union of their first hits.
    hosts = [set() for _ in H]
    required = set()
    for order, init in zip(ORDERS, S):
        cur = set(zip(init, range(512)))

        def advance(i, x, j):
            hosts[i].add(x)
            v = x | BITS[j]
            if (i, j) == (k, t):
                required.add(v)
            else:
                yield H[i][j], v

        for bit in order:
            cur = {u for i, x in cur for u in advance(i, x, BITS.index(bit))}
        seen = set()
        while cur:
            seen |= cur
            cur = {
                u for i, x in cur for j in range(len(BITS)) for u in advance(i, x, j)
            } - seen
    return hosts, required


def repair(a, b, choice, H, S, bad):
    log = Counter()
    examples = []
    cells = past(24, "dispatch")["cells"]
    fixed = [{x for x, t in enumerate(S[0]) if t == i} for i in range(len(H))]
    for i in range(len(H) - 15, len(H)):
        masks = [x for x, t in enumerate(S[0]) if t == i]
        for order in ORDERS:
            j = BITS.index(order[0])
            old = H[i][j]
            for u in range(len(H)):
                if u == old:
                    continue
                # A pair already incompatible immediately needs this same transition changed.
                if not all(
                    intersections(fixed[u] | {x | order[0] for x in masks}, cells)
                ):
                    continue
                H[i][j] = u
                log["initial"] += 1
                C = simulate(H, S, None, cells)[0]
                if not C:
                    examples.append([i, j, u])
                    continue
                arcs = set(hit(H, S, C, cells)[0]) & set(hit(H, S, C[::-1], cells)[0])
                for k, t in arcs:
                    default = H[k][t]
                    hosts, mandatory = requirements(H, S, k, t)
                    if any(g and not all(intersections(g, cells)) for g in hosts):
                        continue
                    for w in range(len(H)):
                        if not all(intersections(hosts[w] | mandatory, cells)):
                            continue
                        if w == default:
                            continue
                        H[k][t] = w
                        log["internal"] += 1
                        if not simulate(H, S, None, cells)[0]:
                            examples.append([i, j, u, k, t, w])
                    H[k][t] = default
            H[i][j] = old
    return [a, b, choice, dict(log), len(examples), examples[:1]]


def run(times, inputs):
    from multiprocessing import Pool

    tasks = []

    def record(*args):
        tasks.append(args)
        return len(tasks) - 1

    result = replay(times, inputs, record)
    with Pool(6) as pool:
        rows = pool.starmap(repair, tasks)
    result["feasible"] = [
        rows[i] if isinstance(i, int) else i for i in result["feasible"]
    ]
    return result
