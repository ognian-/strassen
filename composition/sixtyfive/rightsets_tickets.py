"""One cancellation over two terminal purchases, and matching rounds over physical clients."""

from collections import Counter
from functools import cache
from itertools import combinations, combinations_with_replacement, product

from ..sixtyfour.rightsets_joint import hidden
from ..sixtyfour.rightsets_steer import checks, grants, rates, read
from ._write import emit


def events(e, f, a, b):
    # No waiver, waive first if affordable, or waive second if affordable.
    for c in (0, 1, 2):
        paid = 0
        used = 0
        trace = []
        for j, h in enumerate((a, b), 1):
            affordable = h and e + f - paid >= h + 4
            if affordable:
                if c == j:
                    used += 1
                else:
                    paid += h
            elif c == j:
                break
            trace.append((e + f - paid, paid))
        else:
            assert not paid or e + f - paid >= 4
            yield max(0, paid + 4 * bool(paid) - e), used, c, trace


def clock():
    _, _, raw, tapes, ids = next(v for v in read("swapstreams") if v[0] == "burst")
    groups = Counter(ids)
    data = [(len(w), bytes.fromhex(v)) for w, v in raw]
    controls = grants()
    result = []
    for base in controls:
        f = base["face"]
        variable = base["variable"]
        posted = base["posted"]
        T = [checks(data, v, variable) for v in tapes]
        Q = sorted({rates(k, variable)[0] for k in range(4)})
        states = Counter()
        profile = Counter()
        reverse = Counter()
        plans = []
        for i, v in enumerate(T):
            eligible = []
            need = 0
            for j, (_, _, saved, q, b, e, p) in enumerate(v, 1):
                need = max(need, 4 + (4 if posted and variable else q) - b)
                if need > f:
                    break
                if j >= 3:
                    eligible.append((j, e, bool(p)))
            M = {}
            for j, e, p in eligible:
                states[j, e, p] += groups[i]
                M[j] = {}
                for a, b in product(Q, repeat=2):
                    E = list(events(e, f, a if p else 0, b if p else 0))
                    M[j][a, b] = E

            def price(
                j, a, b, c, M=M, f=f
            ):  # c=code for waive one's stage only, subject to observation
                return min((g for g, u, t, L in M[j][a, b] if t in c), default=f + 1)

            for a, b in product(Q, repeat=2):
                g = min(price(j, a, b, [0]) for j in M)
                w = min(price(j, a, b, [0, 1, 2]) for j in M)
                h = min(price(j, b, a, [0, 1, 2]) for j in M)
                profile[a, b, g, w] += groups[i]
                reverse[g, min(price(j, b, a, [0]) for j in M), w, h] += groups[i]
            hidden = []
            for j in M:
                # The second quote is first seen at the second decision.
                strategy = []
                for a in Q:
                    best = min(
                        (max(price(j, a, b, c) for b in Q), c) for c in ([1], [0, 2])
                    )
                    strategy.append([a, *best])
                hidden.append([max(t[1] for t in strategy), j, strategy])
            plans.append(
                [
                    groups[i],
                    eligible[0],
                    min(hidden),
                    max(
                        min(price(j, a, b, [0, 1, 2]) for j in M)
                        for a, b in product(Q, repeat=2)
                    ),
                ]
            )
        result.append(
            {
                "f": f,
                "posted": posted,
                "variable": variable,
                "Q": Q,
                "states": sorted(states.items()),
                "fees": sorted(profile.items()),
                "order": sorted(reverse.items()),
                "plans": plans,
            }
        )
    return {"control": controls, "results": result}


def matchings(V):
    if not V:
        yield ()
    else:
        for i, b in enumerate(V[1:], 1):
            for R in matchings(V[1:i] + V[i + 1 :]):
                yield ((V[0], b), *R)


def full(n):
    return [
        sorted(
            [
                tuple(sorted((a, n - 1))),
                *(
                    tuple(sorted(((a + i) % (n - 1), (a - i) % (n - 1))))
                    for i in range(1, n // 2)
                ),
            ]
        )
        for a in range(n - 1)
    ]


def rounds():
    clients = read("rightsets_clients", 61)["clients"]
    A = tuple(sorted(u for (u,) in (p for p in clients if len(p) == 1)))
    P = list(combinations(A, 2))
    match = list(matchings(A))
    ref = list(combinations(range(18), 2))
    assert sorted(e for row in full(18) for e in row) == ref
    items = [
        (h, z, tuple(R))
        for h, z, R in read("rightsets_quotas", 62)["clients"]["competitors"]
    ]
    K = [1 << clients.index(list(q)) for q in P]

    @cache
    def fees(H, R):
        projected = min(sum(bool(u & v) for u in set(H)) for v in R)
        physical = min(sum(bool(u & v) for u in H) for v in R)
        return projected, physical

    results = []
    for d, complete in [(1, 0), (2, 0), (3, 0), (4, 0), (5, 1), (6, 1)]:
        M = Counter()
        witness = {}
        for R in combinations_with_replacement(range(len(match)), d - 5 * complete):
            E = tuple(
                sorted(
                    K * complete + [K[P.index(edge)] for j in R for edge in match[j]]
                )
            )
            M[E] += 1
            witness.setdefault(E, R)
        counts = []
        for h, z, F in items:
            bad = [(E, fees(E, F)) for E in M if fees(E, F)[0] < fees(E, F)[1]]
            counts.append(
                [
                    h,
                    z,
                    len(bad),
                    sum(M[E] for E, q in bad),
                    sorted(Counter(q for E, q in bad).items()),
                    witness[bad[0][0]] if bad else None,
                ]
            )
        results.append([d, len(M), sum(M.values()), counts])
    return {
        "teams": A,
        "matchings": match,
        "rounds": results,
        "extension": full(18),
        "hidden": hidden(),
    }


def run():
    return {"rounds": rounds(), "clock": clock()}


if __name__ == "__main__":
    emit(run)
