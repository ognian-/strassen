"""Price ordered responses, erasures and repeated restorations."""

from functools import cache
from itertools import combinations as choose
from itertools import permutations, product
from math import comb, gcd

from ..fiftyseven.movement import read


def owners():
    from ..fiftyfour._borrow import Routes
    from ..fiftyseven import movement_bridge
    from ..fiftysix import firstvacancy as F
    from ..fiftysix import latepacking as L
    from ..fiftythree.owners import sources

    O, rosters = sources()
    result = []
    for j, r in enumerate(rosters):
        B = Routes(O, r)
        old = read("movement", 57)["transfer"]["rosters"][j]
        assert (
            movement_bridge.inspect(j, B, old)
            == read("movement_bridge", 57)["charges"][j]
        )
        P, G, T = F.supplies(B)
        assert P[54] == {45, 106, 172}
        assert G[84] == {78, 211} and G[155] == {166, 22}
        assert G[106] == {45, 172} and G[116] == {78} and G[172] == {45, 106}
        assert G[211] == {78, 84, 0}
        assert {k for k, m in enumerate(P) if m & {211, 45, 78, 147, 166, 155, 84}} == {
            36,
            53,
            54,
            74,
            75,
        }
        assert all(B.H[B.P[k]] not in B.unused for k in (36, 53, 54, 74, 75))
        fresh = sorted(sorted(m) for m in T if m & {211, 45, 78, 147, 166, 84})
        assert fresh == [
            [0, 211],
            [45],
            [45, 166],
            [78],
            [78, 147],
            [84],
            [147],
            [166],
            [211],
        ]
        assert {155, 166, 162, 190} <= set(L.INDEPENDENT)
        rows = []
        for path, edited, _, prices, both in read("firstvacancy")[j]["rows"]:
            p = path.index(208)
            assert path[p : p + 8] == [208, 22, 166, 45, 147, 78, 211, 0]
            assert {36, 53, 54, 74, 75} <= set(edited)
            C = set(both[-1])
            assert {155, 84, 116, 106, 172} <= C and not C & {45, 147, 78, 211, 166}
            rows.append([prices[-1] + 4, prices[-1] + 4, prices[-1] + 4])
        result.append(rows)
    _, (offset, D, raw) = read("chargedcuts")[0][0][3][0]
    assert (offset, raw[0], len(D)) == (2, 63, 16)

    def cost(k, loss):
        offers = []
        for i in range(len(D) - loss):
            cut = D[k] if k <= i else D[0]
            quotes = sorted(
                (
                    D[i]
                    - cut
                    + max(D[-1] - D[t], (D[t - 1] if t > i + 1 else D[0]) - cut),
                    t,
                )
                for t in range(i, len(D))
            )
            offers.append([quotes[loss][0], i, quotes[: loss + 1]])
        return max(offers)

    old = [cost(k, 1) for k in (4, 5)]
    assert [t[0] for t in old] == [64, 70]
    new = [cost(k, 2) for k in range(len(D))]
    return {
        "minimum": min(min(r) for b in result for r in b),
        "prices": result,
        "one": old,
        "two": new,
    }


def ballot(signatures):
    signatures = tuple(signatures)
    assert len(signatures) == len(set(signatures))

    @cache
    def adaptive(S, k, r):
        if len(S) <= 1:
            return True
        if not k:
            return False
        for axis in (0, 1):
            for y in {v[axis] for v in signatures}:
                live = tuple(
                    (j, e - int(signatures[j][axis] != y))
                    for j, e in S
                    if e >= int(signatures[j][axis] != y)
                )
                if not adaptive(live, k - 1, r):
                    break
            else:
                if not r or adaptive(S, k - 1, r - 1):
                    return True
        return False

    def price(e, r):
        S = tuple((j, e) for j in range(len(signatures)))
        M = 2 * e + r + 1
        fixed = min(
            a + b
            for a, b in product(range(M + 1), repeat=2)
            if all(
                a * (x[0] != y[0]) + b * (x[1] != y[1]) >= M
                for x, y in choose(signatures, 2)
            )
        )
        return [fixed, next(k for k in range(fixed + 1) if adaptive(S, k, r))]

    return [[e, r, *price(e, r)] for e, r in product(range(3), range(2))]


def signed():
    old = read("sharedmotion", 57)["calibration"]
    s = old[0]
    S = sorted(set(map(tuple, s["panel"])))
    assert s["arrows"] == [[list(a), list(b), 576] for a, b in permutations(S, 2)]
    assert all(
        t["edges"] == [[0, 0, 3456]]
        for t in old
        if t["law"] in ("trace", "class") and t["power"] == 4
    )
    return {
        "named": ballot(S),
        "shared": ballot(tuple(zip(a, b, strict=True)) for a, b in permutations(S, 2)),
    }


def holes(n):
    import numpy as np

    from ..fiftyfive.overwrite import alphabet, bits
    from ..fiftyfour._hall import slots
    from ..fiftyfour.hallcut import direct

    K = list(slots(n))
    l = len(K)
    D = [1, l, l * l]
    for t in range(3, n + 1):
        m = t - 2
        profiles = {}
        masks = {}
        a = []
        for word in product(K, repeat=m):
            f = direct(word, n, n)
            fits = tuple(
                H
                for H in choose(range(1, n + 1), n - m)
                if f is not None
                and all(
                    sum(i <= x <= j for x in H) <= v
                    for (i, j), v in zip(K, f, strict=True)
                )
            )
            assert masks.setdefault(fits, f) == f
            a.append(profiles.setdefault(f, len(profiles)))
        assert len(profiles) == len(masks) < 65536
        rank = np.array(a, dtype=np.uint16).reshape((l,) * m)
        codes = np.empty((l,) * t + (comb(t, 2),), dtype=np.uint16)
        for c, drop in enumerate(choose(range(t), 2)):
            codes[..., c] = rank.reshape(tuple(1 if j in drop else l for j in range(t)))
        D.append(int(np.unique(codes.reshape(l**t, -1).view(f"V{t * (t - 1)}")).size))
    B = alphabet(n, n)

    def price(t):
        single = comb(t, 2) * D[t] * l ** (n + 2 - t)
        install = l * bits(l) + sum(l * D[i - 1] * bits(D[i]) for i in range(2, t + 1))
        install += comb(t, 2) * D[t] * bits(B[t - 2])
        install += sum(l * B[i - 1] * bits(B[i]) for i in range(max(t - 1, 2), n + 1))
        return [single, install]

    return [n, D, price(n - 1), price(n)]


def losses():
    from ..fiftyseven._defect import Dual, Repairs
    from ..fiftysix import highroute as hr
    from ..fiftysix._signed import setup

    old = read("erased", 57)
    rows = setup(8)[3]
    dual = Dual(hr.trail(hr.FIRST, rows, 13)[0])
    S = Repairs(dual, rows)
    summary = []
    indices = (3, 11)
    assert set(indices) <= dual.free
    for z in old["ends"]:
        order, h = tuple(z["order"]), z["height"]
        wins = [{}, {}]
        both = {}
        layers = []

        def visit(p, g, path, cols, limit, wins=wins, both=both):
            if len(path) == limit:
                for j in range(2):
                    if gcd(*(x[j] for x in cols)) == 1:
                        wins[j].setdefault(path[0], path)
                dets = [abs(a * d - b * c) for (a, b), (c, d) in choose(cols, 2)]
                assert all(d % 2 == 0 for d in dets)
                if gcd(*dets) == 2:
                    both.setdefault(path[0], path)
                return
            for j, q, k, a in S.children(p, g):
                visit(q, k, path + (j,), cols + [(a.values[3], a.values[11])], limit)

        for d in range(1, 6):
            visit(order, h, (), [], d)
            L = set(wins[0]) & set(wins[1])
            layers.append([*[sorted(w) for w in wins], sorted(L), sorted(both)])
            if both:
                break
        assert both and L
        k = next(i + 1 for i, a in enumerate(layers) if a[2])
        p = min(layers[k - 1][2])
        summary.append(
            {
                "price": [k, len(layers)],
                "single": [w[p] for w in wins],
                "both": min(both.values(), key=lambda w: (len(w), w)),
                "layers": layers,
            }
        )
    return summary


def run(times, inputs):
    levels = [holes(n) for n in (3, 4, 5)]
    assert levels[0][1] == [1, 6, 36, 216] and levels[1][1] == [1, 10, 100, 1000, 8873]
    return {
        "owners": owners(),
        "questions": signed(),
        "holes": levels,
        "erasures": losses(),
    }
