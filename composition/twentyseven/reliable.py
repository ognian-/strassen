"""Post hoc. A third deletion after choosing seven probes."""

from functools import cache
from itertools import combinations
from ..twentysix.knots import suff, histories, observe, proof, pure_word
from .common import get


def run(times, inputs):
    panel = get("reliable")
    words, ks = zip(*suff(6))
    # Cost 34 leaves exactly three possible length profiles.
    short = [v for v in panel["through_four"] if all(len(words[i]) == 4 for i in v)]
    groups = [(tuple(v), tuple(range(52, len(words)))) for v in short]
    groups.extend((g, tuple(range(52, len(words)))) for g in combinations(range(8), 2))
    groups.extend(
        ((i, j, k), tuple(range(52, len(words))))
        for i in range(8)
        for j, k in combinations(range(8, 52), 2)
    )
    bad = {}
    rounds = []
    for h in (0, 20, 50, 100):
        if not h:
            vals = [m for _, m in histories(4)]
        else:
            vals = []
            for a in range(1 - h, h, 2):
                for b in range(-h, h + 1, 2):
                    for c in range(-h, h + 1, 2):
                        d, r = divmod(1 + b * c, a)
                        if not r and abs(d) <= h:
                            vals.append((a, b, c, d))

        @cache
        def col(i):
            return [observe(m, [ks[i]])[0] for m in vals]

        @cache
        def ok(t):
            if t in bad:
                return False
            if proof([ks[i] for i in t]):
                return True
            seen = {}
            for j, u in enumerate(zip(*(col(i) for i in t))):
                if u in seen:
                    bad[t] = [pure_word(vals[seen[u]]), pure_word(vals[j]), u]
                    return False
                seen[u] = j
            return True

        kept = []
        pairs = total = 0
        for g, ids in groups:
            if not all(ok(t) for t in combinations(g, 3)):
                continue
            possible = [
                i for i in ids if all(ok((x, y, i)) for x, y in combinations(g, 2))
            ]
            if len(possible) < 7 - len(g):
                continue
            E = {
                (i, j)
                for i, j in combinations(possible, 2)
                if all(ok((a, i, j)) for a in g)
            }

            def extend(prefix, opts):
                if len(prefix) + len(g) == 7:
                    yield prefix
                else:
                    for j, v in enumerate(opts):
                        if all(ok((x, y, v)) for x, y in combinations(prefix, 2)):
                            yield from extend(
                                (*prefix, v), [x for x in opts[j + 1 :] if (v, x) in E]
                            )

            triples = list(extend((), possible))
            total += len(triples)
            pairs += len(E)
            if triples:
                kept.append((g, sorted(set().union(*triples))))
        rounds.append([h, len(vals), pairs, total, len(kept)])
        groups = kept
        if not groups:
            break
    return dict(
        control=len(short),
        rounds=rounds,
        remaining=groups,
        bad=[[t, *v] for t, v in sorted(bad.items())],
    )
