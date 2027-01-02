"""One more protected coordinate, one withdrawal and two extra neutral pairs."""

from collections import Counter
from itertools import combinations

from ..sixtyfive.choicescommute import inputs, s
from ..sixtyfive.choicesfour import quadratic
from ..sixtyfive.choicestwo import Verify, loads, past, route, word
from ..sixtyfour.choicestriple import gaps
from ._write import emit


def flag():
    _, v, b, *_ = quadratic()
    code = [x * 2 + (x.bit_count() % 2) for x in v]
    colors = {
        x ^ (y * 2 + h): i * 2 + h
        for x in code
        for i, y in enumerate(b)
        for h in range(2)
    }
    weights = Counter((x ^ y).bit_count() for x, y in combinations(code, 2))
    assert len(colors) == 65536 and min(weights) == 6
    P = [0]
    for j in range(8):
        P += [x ^ (313 << j) for x in P]
    linear = Counter(z.bit_count() for z in P[1:])
    assert min(linear) == 5 and max(P) < 65536
    return {"nonlinear": weights, "linear": linear}


def invoices():
    W = past(61, "choicesdispatch")["base"]
    V = Verify()

    def exact(h, k, mixed, extra):
        v = word(W, h, k, mixed, extra)
        p = loads(route(V, v, 1017), k)
        base = 632 + 26 * (31 + 2 * ((k - 14) // 2)) - (8 if k % 2 else 22)
        assert max(p) == 26 and sum(p) == base + 12 * extra
        return v, p

    out = []
    for h in (15, 16):
        for mixed in (False, True):
            for e in (0, 2, 4):
                x, p = exact(h, h, mixed, e)
                for k in [h + 1, h + 3] if mixed else [h + 2, h + 6]:
                    for t in (0, 2, 4):
                        y, q = exact(h, k, mixed, t)
                        m = next(
                            (i for i, (a, b) in enumerate(zip(x, y)) if a != b),
                            min(len(x), len(y)),
                        )
                        b = next(
                            (i for i, (a, b) in enumerate(zip(p, q)) if a != b),
                            min(len(p), len(q)),
                        )
                        out.append([h, mixed, e, k, t, m, b, min(m, b - 1)])
    return out


def stock():
    P, _L, paid, _, old, _ = inputs()
    I, _, T = P

    def terms(t):
        return [
            (i, int(t in s.sides(z)[0])) for i, (_, *z) in enumerate(paid) if t in z[1:]
        ]

    table = []
    for t in sorted(old):
        touches = terms(t)
        if len(touches) < 2 or any(t in z[1:] for z in T):
            continue
        side = t in I
        assert all(q == (side ^ (i % 2)) for i, (_, q) in enumerate(touches))
        table.append(touches)
    return table


def compiler():
    rows = []
    for mode in ("price", "audit"):
        D = gaps(mode)
        for k in (3, 5, 7, 9, 11):
            for early in (0, 1):
                q = k + 1
                c, i = ((q, 1, -q, -1), 0) if early else ((1, k, -k, -1), 1)
                exact = 1000
                for d in D:
                    x = d[i] * c[i]
                    y = sum(a * b for a, b in zip(c, d)) - x
                    z = max(abs(x + y), abs(x) + abs(y) - 2)
                    assert z >= q
                    exact = min(exact, z)
                rows.append([mode, k, early, c, i, exact])
    return rows


def run():
    return {
        "flag": flag(),
        "dispatch": invoices(),
        "terms": stock(),
        "compiler": compiler(),
    }


if __name__ == "__main__":
    emit(run)
