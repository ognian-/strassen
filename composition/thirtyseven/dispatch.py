"""Use deterministic descendant pairs to bound every two-arm split."""

from .common import past
from ..thirtyfour.fold import triple, replay
from itertools import combinations, product
from functools import cache


def run(times, inputs):
    panel = {v[1]: v for v in past(32, "fold")["literal"]}
    choices = {
        k: [i for i, g in enumerate(v[3]) if len(g) == 2] for k, v in panel.items()
    }

    @cache
    def allowed(a, b):
        # A merge needs intersecting literal labels at every common suffix.
        # Each unequal pair forces the two-element member(s) to split.
        _, _, _, G, H, _ = panel[a]
        _, _, _, K, L, _ = panel[b]
        owner = {x: i for i, g in enumerate(K) for x in g}
        buckets = {}
        for i, g in enumerate(G):
            for x in g:
                todo = [(i, owner[x])]
                seen = set()
                r = s = None
                while todo:
                    p, q = todo.pop()
                    if (p, q) in seen:
                        continue
                    seen.add((p, q))
                    if G[p] != K[q]:
                        if set(G[p]).isdisjoint(K[q]):
                            break
                        if len(G[p]) == 2:
                            if r is not None and r != p:
                                break
                            r = p
                        if len(K[q]) == 2:
                            if s is not None and s != q:
                                break
                            s = q
                    todo.extend(zip(H[p], L[q]))
                else:
                    # Use only the first symbol of a nonsplit doubleton.
                    if len(g) == 2 and x != g[0]:
                        if r is not None and r != i:
                            continue
                        r = i
                    buckets[r, s] = buckets.get((r, s), 0) | (1 << x)
        return {
            (u, v): sum(buckets.get(k, 0) for k in set(product((u, None), (v, None))))
            for u, v in product([None, *choices[a]], [None, *choices[b]])
        }

    best = None
    summary = []
    for tags, initial in sorted(past(34, "fold")["triples"], key=lambda t: t[1]):
        potential = []
        for a, b in combinations(tags, 2):
            (c,) = set(tags) - {a, b}
            ab = allowed(a, b)
            ac = allowed(c, a)
            bc = allowed(c, b)
            total = sum(panel[i][2] for i in tags) + 2
            for u, v in product(choices[a], choices[b]):
                price = (
                    total
                    - ab[u, v].bit_count()
                    - (ac[None, u] | bc[None, v]).bit_count()
                )
                potential.append((price, a, b, c, u, v))
        count = 0
        for lb, a, b, c, u, v in sorted(potential):
            if best and lb >= best[0]:
                break
            count += 1

            def arm(y, k, mode):
                x, _, n, g, h, _ = panel[y]
                if k is None:
                    return panel[y]
                H = [[t + (n - k) if t == k and mode else t for t in r] for r in h]
                return [
                    x,
                    y,
                    n + 1,
                    [*g[:k], g[k][:1], *g[k + 1 :], g[k][1:]],
                    [*H, H[k]],
                    None,
                ]

            for flags in product(range(2), repeat=2):
                arms = [arm(a, u, flags[0]), arm(b, v, flags[1]), arm(c, None, 0)]
                price, cl, go = triple(arms)
                assert price >= lb
                if best is None or price < best[0]:
                    for x, y, n, g, h, _ in arms:
                        replay(x, y, g, h)
                        assert all(
                            go[cl[y, i]] == [cl[y, t] for t in row]
                            for i, row in enumerate(h)
                        )
                    best = [price, a, b, c, u, v, flags]
        summary.append([tags, initial, len(potential), min(potential)[0], count])
    return dict(best=best, rows=summary)
