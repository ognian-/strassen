"""Crossings for fixed suspect positions and for a deletion followed by an error."""

import json
from itertools import combinations
from functools import cache
from time import perf_counter
from ..twentysix import knots as k, reliable
from .common import get, ARCHIVE


def less(words, actions):
    # Can four suspect positions be protected with total cost at most 16?
    bad = {}
    open_sets = []
    initial = 0
    values = list(k.histories(4))
    table = list(zip(*(k.observe(v, actions) for _, v in values)))

    @cache
    def failed(a, x, y):
        seen = {}
        for i, s in enumerate(zip(table[a], table[x], table[y])):
            if s in seen:
                bad[a, x, y] = [values[seen[s]][0], values[i][0], s]
                return True
            seen[s] = i
        return False

    for i in range(52, len(words)):
        for t in combinations(range(8), 3 if len(words[i]) == 6 else 4):
            initial += 1
            if not any(failed(i, x, y) for x, y in combinations(t, 2)):
                open_sets.append((i, *t))
    rounds = []
    for h in (20, 50, 100):
        if not open_sets:
            break
        pool = []
        for a in range(1 - h, h, 2):
            for b in range(-h, h + 1, 2):
                for c in range(-h, h + 1, 2):
                    d, r = divmod(1 + b * c, a)
                    if not r and abs(d) <= h:
                        pool.append((a, b, c, d))

        @cache
        def col(j):
            return [k.observe(v, [actions[j]])[0] for v in pool]

        @cache
        def clash(i, x, y):
            seen = {}
            for j, s in enumerate(zip(col(i), col(x), col(y))):
                if s in seen:
                    bad[i, x, y] = [k.pure_word(pool[seen[s]]), k.pure_word(pool[j]), s]
                    return True
                seen[s] = j
            return False

        open_sets = [
            (i, *t)
            for i, *t in open_sets
            if not any(clash(i, x, y) for x, y in combinations(t, 2))
        ]
        rounds.append([h, len(pool), len(open_sets)])
    return dict(
        initial=initial,
        boxes=rounds,
        remaining=open_sets,
        collisions=[[t, *v] for t, v in sorted(bad.items())],
    )


def run(times, inputs):
    started = perf_counter()
    for module in (k, reliable):
        name = module.__name__.split(".")[-1]
        assert json.loads(json.dumps(module.run({}, ARCHIVE))) == get(name)
    times["controls"] = perf_counter() - started
    words, actions = zip(*k.suff(8))

    def certify(panel, suspects):
        ans = []
        r = list(map(k.matrix, panel))
        assert all(len(words[actions.index(t)]) == len(w) for w, t in zip(panel, r))
        for a in combinations(suspects, 2):
            kept = [j for j in range(len(r)) if j not in a]
            proof = k.proof([r[j] for j in kept])
            assert proof
            ans.append([kept, proof])
        return dict(panel=panel, proofs=ans)

    five = get("reliable")["winner"]
    six = five + ["ABBaaB"]
    seven = six + ["bAAAAAba"]
    experiments = [
        certify(["Ab", "aBAA", "aBBB", "ab", "ab"], [3, 4]),
        certify(["aBAA", "aBBB", "Ab", "Ab", "Ab"], [2, 3, 4]),
        certify(["aaaB", "Ab", "abAA", "aBaa", "Abaa"], [1, 2, 3, 4]),
        certify(five, range(5)),
    ]
    extended = []
    for panel in [six, seven]:
        r = list(map(k.matrix, panel))
        proofs = [
            [t, k.proof([r[i] for i in t])] for t in combinations(range(len(r)), 3)
        ]
        assert all(v for _, v in proofs)
        extended.append(dict(panel=panel, proofs=proofs))
    t = perf_counter()
    lower = less(words, actions)
    times["suspect"] = perf_counter() - t
    t = perf_counter()
    count = 0
    for j in range(6):
        probes = tuple(k.matrix(w) for i, w in enumerate(six) if i != j)
        for _, m in k.histories(4):
            s = k.observe(m, probes)
            assert reliable.correct(s, probes) == m
            for i in range(5):
                changed = list(s)
                changed[i] += 2
                assert reliable.correct(changed, probes) == m
                count += 1
    times["correction"] = perf_counter() - t
    return dict(
        suspect=experiments,
        extended=extended,
        actions=words,
        lower=lower,
        corrections=count,
    )
