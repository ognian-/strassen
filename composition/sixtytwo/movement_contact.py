"""Sharp fixed and live quantities for correlated origins."""

from fractions import Fraction as Q

from ..sixty import movement_pascal as p
from ..sixtyone.movement_ridge import shifted
from ._write import emit


def centers(d):
    n = p.num(Q("37.8") + d)

    def pair(h):
        def f(X):
            m, u = X
            A = p.track(p.Dual(m - h, 1), p.Dual(n), p.Dual(u, 0, 1), 1)[0][1]
            B = p.track(p.Dual(m + h, 1), p.Dual(n), p.Dual(u, 0, 1), 1)[0][2]
            return [A.a, B.a], [[A.n, A.w], [B.n, B.w]]

        guess = p.improve([Q("40.34"), Q("5.003")], f, 5)
        (m, u), c = p.certify(guess, f, Q("1e-25"))
        return m, u, c

    m, u, _ = pair(0)
    assert (m - 3 * d).l > p.num(Q("39.75")).h and (m + 3 * d).h < p.num(Q("41.125")).l
    rows = []
    for cells in [1, 2, 3, 4, 8]:
        t, w, g = pair(d / cells)
        assert (t + d / cells - m).l > 0 and (m + d / cells - t).l > 0
        rows.append([cells, *[x.report(16) for x in (t, w, u - w)], g])
    assert rows[0][2] == list(shifted(d)["widths"][1])
    return [str(d), m.report(16), u.report(16), rows]


def run():
    assert 577 * 4230 < 6570 * 641 and 305 > 86.5 + 57.7
    return {"centers": [centers(Q(1, r)) for r in (100, 32, 16)]}


if __name__ == "__main__":
    emit(run)
