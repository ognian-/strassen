"""One physical horizon for a three-way coalition and its exact swap charges."""

from functools import cache
from itertools import combinations

from ..fiftynine.durable import hits
from ..fiftysix import retained as pur


def classify(E, raw, sig, roster, arrivals, mode):
    K = list(E)
    G = [450, 486, 563, 576, 702, 774]
    u = [g for g in G for _ in range(10)]
    u[20:30] = [w for w in range(559, 564) for _ in range(2)]
    F = [K[w] for w in u]
    assert len(hits(F, 10)) == 60
    U = pur.union(F)
    common = []
    for j in range(6):
        x = U & ~pur.union(F[: 10 * j] + F[10 * j + 10 :])
        for w in F[10 * j : 10 * j + 10]:
            x &= w
        assert x
        common.append(x)
    R = U & ~pur.union(K[i] for i in [*G[:2], 559, *G[3:]])
    assert R.bit_count() == 4
    outside = [i for i, x in enumerate(K) if x & ~U]
    assert all(K[i] & R == R for i in outside)
    rescue = {
        i: sum(1 << j for j, y in enumerate(common) if y & ~K[i]) for i in outside
    }
    reps = {}
    for i in outside:
        reps.setdefault((K[i] & ~U, rescue[i]), i)
    labels = list(reps.values())
    masks = sorted(set(rescue.values()))
    first = (
        next(
            L for k in range(1, 7) for L in combinations(masks, k) if pur.union(L) == 63
        )
        if mode == "recent"
        else ()
    )
    private = None
    for s in combinations(labels, 3):
        if mode == "recent" and pur.union(rescue[i] for i in s) != 63:
            continue
        if all(pur.private(tuple(K[i] & ~U for i in s))):
            private = s
            break
    fixed = (180, 809, 845)
    assert all(pur.private(tuple(K[i] & ~U for i in fixed)))
    if mode == "recent":
        assert rescue[180] & 1

    @cache
    def cost(released, q):
        return min(
            (len(pur.swaps(released, raw[t])), t, a)
            for a, b, c in E[K[q]]
            if (c, b) in arrivals
            for t, j in enumerate(sig)
            if j == a
        )

    issue = [cost(roster[i % 9], v) for i, v in enumerate(u)]

    def test(v, w, z):
        F = [K[i] for i in u]
        prior = [i[1] for i in issue]
        audit = []
        for t, (r, a) in enumerate(
            [
                (0, 180 if mode == "recent" else 486),
                (0, 486),
                (10, 180),
                (30, 180),
                (10, 486),
                (30, 486),
                (40 + v, fixed[v]),
                (50, fixed[w]),
                (51, z),
            ],
            1,
        ):
            c, b, j = cost(raw[prior[r]], a)
            F[r] = K[a]
            active = hits(F, 10 - t)
            audit.append([r, a, b, j, c, len(active)])
            if t < 9:
                assert len(active) >= 10 - t + int(t == 1 and mode == "recent")
            prior[r] = b
        return audit

    scripts = []
    for v in range(3):
        for w in range(3):
            scripts.append([v, w, [test(v, w, z) for z in (*fixed, 486)]])
    outgoing = raw[issue[51][1]]
    allacts = []
    for i in outside:
        m = sum(1 << j for j, z in enumerate(fixed) if K[i] & ~(U | K[z]))
        # Since all occupied labels currently occur at least twice,
        # the arrival must itself supply one outside clause.
        allacts.append([m, i, *cost(outgoing, i)])
    open_common = min(((w[2], w[1]) for w in allacts if w[0] == 7), default=(None, 486))
    return {
        "menus": [len(outside), len(reps), masks, first, private],
        "rescues": None if private is None else [rescue[i] for i in private],
        "issue": issue,
        "total": sum(t[0] for t in issue),
        "scripts": scripts,
        "unrestricted": open_common,
        "decisions": [
            [m, *min((w[2], w[1]) for w in allacts if w[0] == m)]
            for m in sorted({w[0] for w in allacts})
        ],
        "tags": [
            [i, E[K[i]][0]]
            for i in sorted({*fixed, *u, open_common[1], *(private or ())})
        ],
    }


def run():
    data = pur.past(54, "priorityclauses")
    masks = [pur.expand(q, len(data["marks"])) for q in data["parts"]]
    raw, sig, roster, arrivals = pur.alphabets()
    return {
        mode: classify(
            pur.letters(mode, data, masks)[0], raw, sig, roster, arrivals, mode
        )
        for mode in ("first", "recent")
    }
