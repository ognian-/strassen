"""One private prefix before a final purchase. Exact Green conflict intervals."""

from bisect import bisect_left
from collections import Counter
from fractions import Fraction as Q
from itertools import combinations, pairwise, product

from pysat.solvers import Solver

from ..sixtyfour import renewal as old
from ._write import emit

A, B, C = old.A, old.B, old.C
D = (C - A) | {128}
SCALES = (Q(1), Q(3, 4), Q(5, 9))


def segment(w, reset):
    # state = previous role, whether the singleton 128 has been spent.
    # The other two roles each have four fresh masks.
    states = {(None, False): ()}
    for letter in w:
        nxt = {}
        for (r, spent), path in states.items():
            for new in {"a": "ax", "d": "bx", "b": "b"}[letter]:
                if new == "x" and r != "x" and spent and not reset:
                    continue
                key = (new, spent or new == "x")
                s = path + (new,) * (new != r)
                if key not in nxt or (len(s), s) < (len(nxt[key]), nxt[key]):
                    nxt[key] = s
        states = nxt
    w0 = min(states.values(), key=lambda z: (len(z), z))
    use = {"a": sorted(A - {128}), "b": sorted(B & D), "x": [128] * 2}
    masks = [use[j].pop(0) for j in w0]
    assert reset or len(set(masks)) == len(masks)
    j = 0
    for s in w:
        while masks[j] not in {"a": A, "b": B, "d": D}[s]:
            j += 1
    assert j + 1 == len(masks) and set(masks) <= C
    return masks


def pooled():
    bills = Counter()
    witness = {}
    for b in range(11):
        for d in combinations([i for i in range(11) if i != b], 2):
            w = "".join("b" if i == b else "d" if i in d else "a" for i in range(11))
            reset, fixed = segment(w, True), segment(w, False)
            h = len(reset) - 1, len(fixed) - 1
            bills[h] += 78
            witness.setdefault(h, [w, reset, fixed])
    return [[*h, bills[h], *witness[h]] for h in sorted(bills)]


def replies():
    oldpanels = old.read("campaign63/renewal_clients")
    stock, names = old.inventory(old.read("campaign60/clients"), False)
    assert min(stock[k] for k in (42, 128)) >= 4
    out = []
    for past, panel in zip(old.clients(), oldpanels, strict=True):
        opening = {s for s, _ in panel["opening"]}
        for (y, price, kinds, _, _), (u, states, _, _) in zip(
            past, panel["cells"], strict=True
        ):
            assert y == u
            for early in range(2):
                todo = [(k, s) for k, s in kinds if int(k in A) == early]
                if not todo:
                    continue
                groups = [{} for _ in range(2)]
                for k, s in todo:
                    for i, r in states:
                        groups[old.sep(k, i, 7)][i] = r
                cut = 42 if early else 128
                exclude = opening | {s for k, s in kinds}
                suffix = [s for s in names[cut] if s not in exclude][:price]
                assert len(suffix) == price
                for cell in groups:
                    for (i, a), (j, b) in combinations(cell.items(), 2):
                        assert price * old.sep(cut, i, j) > a + b
                out.append(
                    [y, early, todo, [sorted(c.items()) for c in groups], cut, suffix]
                )
    return out


def forbidden():
    Qs = []
    for i, c in enumerate(SCALES):
        for j, d in enumerate(SCALES):
            # BC-c collides with AB or AC-d
            for lo, hi in [(Q(1, 8), Q(1, 3)), (2 * d / 3, 7 * d / 8)]:
                a = max(lo, 1 / (7 * c))
                b = min(hi, 1 / (2 * c))
                if b >= a and a + 1 / c <= 2:
                    Qs.append([j, i, a + 1 / c, min(2, b + 1 / c)])
            if c < d:
                a, b = max(1 / (7 * c), 1 / (7 * d)), min(1 / (2 * c), 1 / (2 * d))
                if a <= b:
                    Qs.append(
                        [j, i, (b + 1 / c) / (b + 1 / d), (a + 1 / c) / (a + 1 / d)]
                    )
    return Qs


def bins(v):
    x = [Q(1)]
    while x[-1] < 2:
        x.append(min(2, x[-1] * Q(v + 1, v)))
    return x


def graph(width, box):
    x = bins(width)
    X = list(pairwise(x)) if box else [(r, r) for r in x]
    n = len(X)
    edges = set()
    for i, j, u, v in forbidden():
        for k, (a, b) in enumerate(X):
            lo, hi = a * u, b * v
            for m, (c, d) in enumerate(X):
                if lo <= d and hi >= c:
                    edges.add((i * n + k, j * n + m))
    return n, sorted(edges)


def colour(n, edges, k):
    def z(i, r):
        return 1 + i * k + r

    with Solver(name="g3") as S:
        for i in range(3 * n):
            S.add_clause([z(i, r) for r in range(k)])
        for i, j in edges:
            for r in range(k):
                S.add_clause([-z(i, r), -z(j, r)])
        if not S.solve():
            return None
        m = set(S.get_model())
        return [
            "".join(
                str(next(r for r in range(k) if z(i, r) in m))
                for i in range(j * n, (j + 1) * n)
            )
            for j in range(3)
        ]


def decode(x, y, ans, splits, plan):
    r = x / y
    possibilities = set()
    for index, c in enumerate(SCALES):
        for a, b, names in ((y, x, "AB"), (y, y - x / c, "AC"), (x + y / c, x, "BC")):
            if Q(1, 2) <= a <= 1 and Q(1, 8) <= b / a <= Q(1, 3):
                j = max(0, bisect_left(splits, 2 * a) - 1)
                if plan[index][j] == ans:
                    possibilities.add((a, b, names))
    assert 0 < r < 1 and len(possibilities) == 1
    return possibilities.pop()


def physical(plan):
    splits = bins(40)
    out = []
    for *_, v, t, m in old.read("campaign61/renewal_references")["green"]["bins"]:
        v, t, m = map(Q, (v, t, m))
        n = 0
        for g, rho, c in product(
            (Q(1, 2), Q(5, 8), Q(19, 24), Q(1)), (Q(1, 8), Q(2, 9), Q(1, 3)), SCALES
        ):
            ans = plan[SCALES.index(c)][max(0, bisect_left(splits, 2 * g) - 1)]
            a, b = g * v, g * rho * v
            Y = g * t + g * rho * (m - t)
            for x, y, names in (
                (b, a, "AB"),
                (c * (a - b), a, "AC"),
                (b, c * (a - b), "BC"),
            ):
                h, f, w = decode(x / v, y / v, ans, splits, plan)
                assert (a, b, names) == (v * h, v * f, w) and t + (Y - h * t) / f == m
                n += 1
        out.append(n)
    return out


def run():
    n, E = graph(28, False)
    assert colour(n, E, 4) is None
    m, G = graph(40, True)
    plan = colour(m, G, 5)
    assert plan
    return {
        "proof": replies(),
        "calendar": pooled(),
        "pilot": old.pilots(),
        "early": [[n, len(E), 4], [m, len(G), plan], physical(plan)],
        "intervals": [[i, j, str(a), str(b)] for i, j, a, b in forbidden()],
        "late": old.green(),
    }


if __name__ == "__main__":
    emit(run)
