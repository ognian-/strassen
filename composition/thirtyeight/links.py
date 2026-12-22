"""Expand the histories at a single corner before testing priority orders."""

from ..thirtysix import links
from .common import get
from itertools import permutations
from collections import Counter, deque
from functools import cache


def run(times, inputs, observer=None):
    panel = get("links")
    bad = set(tuple(e) for c in panel["constraints"] for e in c)

    def orders(left):
        if not left:
            yield ()
        for v in sorted(left):
            if not any(a not in left and b == v and c in left for a, b, c in bad):
                for rest in orders(left - {v}):
                    yield (v, *rest)

    perms = list(orders(set(panel["common"][0])))
    assert len(perms) == 3308
    results = []
    common = {r[:i] + (0,) + r[i:] for r in perms for i in range(len(r) + 1)}

    def inspect(mode, *args):
        if mode != "reload":
            return
        paid, live, full, small, suffix = args
        rows, rest = panel["logs"][len(results)]
        out = []
        for start, g, sizes in rows:
            orig = {(s, tuple(p), d) for s, p, D in g for d in D}
            start = frozenset(start)
            V = set()
            for p in permutations(sorted(small.keys() - start)):
                for s in sorted(live(start)):
                    for d in range(len(p) + 1):
                        U = start
                        for i, j in enumerate((*p, None)):
                            missing = s if i < d else None
                            if len(live(U) - {missing}) > 21:
                                break
                            if j:
                                if missing in full[j] or full[j] & (small.keys() - U):
                                    break
                                U = U | {j}
                        else:
                            V.add((s, p, d))
            assert orig <= V

            def neighbours(v, coupled):
                a, w, t = v
                for b in live(start):
                    for d in range(
                        max(0, t - int(coupled)), min(t + int(coupled), len(w)) + 1
                    ):
                        if b != a and (b, w, d) in V:
                            yield b, w, d
                for d in [t - 1, t + 1]:
                    if (a, w, d) in V:
                        yield a, w, d
                for j in range(len(w) - 1):
                    q = w[:j] + (w[j + 1], w[j]) + w[j + 2 :]
                    for d in range(t - int(coupled), t + int(coupled) + 1):
                        if (coupled or j + 1 != t) and (a, q, d) in V:
                            yield a, q, d

            old = {v: set(neighbours(v, False)) & orig for v in orig}

            def reach(G, seeds):
                seen = {v: None for v in seeds}
                queue = deque(sorted(seeds))
                while queue:
                    u = queue.popleft()
                    for z in sorted(G[u]):
                        if z not in seen:
                            seen[z] = u
                            queue.append(z)
                return seen

            seed = reach(old, [min(orig)])
            assert len(seed) in sizes
            paths = []
            for paired in (False, True):
                G = {v: set(neighbours(v, paired)) for v in V}
                if observer:
                    observer(orig, set(seed), G, paired)
                trace = reach(G, seed)
                candidates = set(trace) & (orig - seed.keys())

                def path(u):
                    return ([] if trace[u] is None else path(trace[u])) + [u]

                bridge = min(
                    (path(u) for u in candidates), key=lambda p: (len(p), p), default=[]
                )
                paths.append([len(trace), bridge])

            # Compare operation words with one distinguished reload symbol.
            # Ties on the actual word go to the smaller saved operand.
            @cache
            def sinks(order):
                def score(v):
                    s, p, d = v
                    return tuple(order.index(i) for i in p[:d] + (0,) + p[d:]), s

                return tuple(
                    sum(all(score(v) < score(w) for w in adj) for v, adj in H.items())
                    for H in (old, G)
                )

            keep = set(g[0][1]) | {0}
            hist = Counter(
                sinks(tuple(v for v in r[:i] + (0,) + r[i:] if v in keep))
                for r in perms
                for i in range(len(r) + 1)
            )
            common.intersection_update(
                {r for r in common if sinks(tuple(v for v in r if v in keep))[1] == 1}
            )
            out.append([sorted(start), len(orig), len(V), paths, sorted(hist.items())])
        results.append([out, rest])

    links.run(times, inputs, inspect)
    if observer:
        observer(None, None, None, sorted(common))
    return dict(graphs=results, common=len(common), example=min(common, default=None))
