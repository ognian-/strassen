"""LXI. Nonnegative tariffs on the actual private spare rights."""

from itertools import combinations

from ..sixty.calibrationskits import PAIRS, WANTS, names, signature, solve
from .calibrations import old, save


def mask(J):
    return sum(1 << j for j in J)


def receipt(K, single, actions, solution):
    W = {i: (c, m) for i, c, m in solution}
    out = []
    for i, pair in enumerate(PAIRS):
        cover, opt = W.get(i, (0, 0))
        triple, _, m = actions[i][opt]
        right = (m if cover else single[pair]) & K
        out.append([triple, [pair, *[WANTS[j] for j in names(cover)]], names(right)])
    return out


def inspection(base, prior):
    pots, single, actions = signature(prior["start"])
    kits = [mask(J) for J in combinations(pots, 5)]
    kits = [k for k in kits if all(k & m for m in single.values())]
    assert len(kits) == 132
    rights = {
        tuple(p): mask(a[0])
        for (_, W, _), a in zip(base["leaves"], prior["rows"], strict=True)
        for p in W
    }
    labels = sorted((p, j) for p in rights for j in names(rights[p]))
    assert len(labels) == 90
    lookup = {r: i for i, r in enumerate(labels)}
    key = (4, 7)
    a, b, c = names(rights[key])
    assert (a, b) == (6, 17)
    assert c in (24, 25)

    def test(r):
        cap = 22 if r == 1 else 15
        possible = {}
        feasible = {}
        forced = []
        for K in kits:
            required = 0
            offers = []
            reach = {p: 0 for p in rights}
            for i, A in enumerate(actions):
                p = PAIRS[i]
                s = single[p] & K
                if s.bit_count() <= r * ((cap - 1) // 7):
                    reach[p] |= s
                else:
                    required |= 1 << i
                for l, (_, h, g) in enumerate(A):
                    s = g & K
                    if 0 < s.bit_count() <= r * ((cap - 1) // 8):
                        reach[p] |= s
                        for z in names(h):
                            reach[WANTS[z]] |= s
                        offers.append((i, l, h, s))
            if not all(reach.values()):
                continue
            bad = mask(
                lookup[p, j] for p, t in rights.items() for j in names(t & ~reach[p])
            )
            possible[K] = bad
            if not reach[key] >> c & 1:
                continue
            forced.append([names(K), names(reach[key])])

            def active(i, l, h, s, reach=reach):
                if rights[PAIRS[i]] & reach[PAIRS[i]] & ~s:
                    return 0
                return mask(
                    z for z in names(h) if not rights[WANTS[z]] & reach[WANTS[z]] & ~s
                )

            allowed = [(i, m, l) for i, l, h, s in offers if (m := active(i, l, h, s))]
            for i, p in enumerate(PAIRS):
                if reach[p] & rights[p] & ~(single[p] & K):
                    required |= 1 << i
            sol = solve(required, allowed)
            if sol is not None:
                rows = receipt(K, single, actions, sol)
                lost = set(labels) - {
                    (p, j) for _, W, options in rows for p in W for j in options
                }
                assert mask(lookup[t] for t in lost) == bad
                feasible[bad] = [names(K), rows]
        dropped = mask(lookup[key, j] for j in [17, c])
        unmatched = [
            (names(K), names(B))
            for K, B in possible.items()
            if B & dropped != dropped and not any(B & m == m for m in feasible)
        ]
        assert not unmatched and len(feasible) == 1
        winner = next(iter(feasible))
        assert winner == mask(i for i, (_, j) in enumerate(labels) if j in (6, 11, 17))
        assert all(B >> lookup[key, 17] & 1 for B in possible.values())
        return {
            "forced": forced,
            "lower": len(possible),
            "matched": [
                [[labels[j] for j in names(B)], v] for B, v in feasible.items()
            ],
            "unmatched": unmatched,
        }

    return [test(1), test(2)]


def run():
    return [
        inspection(base, prior)
        for base, prior in zip(
            old(58, "calibrations_spares"), old(59, "cohort")["spares"], strict=True
        )
    ]


if __name__ == "__main__":
    save(run())
