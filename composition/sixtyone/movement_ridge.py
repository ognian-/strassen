"""Loss of transverse maximality along the Pascal contact curve."""

import json
from argparse import ArgumentParser
from fractions import Fraction as Q
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory

from ..sixty import movement_pascal as old


def shifted(delta):
    n = old.num(Q("37.8") + delta)

    def pair(d, target):
        def f(X):
            m, u = X
            A = old.track(old.Dual(m - d, 1), old.Dual(n), old.Dual(u, 0, 1), 1)[0][1]
            B = old.track(
                old.Dual(m + d, 1), old.Dual(n), old.Dual(u + target, 0, 1), 1
            )[0][2]
            return [A.a, B.a], [[A.n, A.w], [B.n, B.w]]

        guess = old.improve([Q("40.34"), Q("5.003")], f, 5)
        (m, u), c = old.certify(
            guess, f, Q("1e-25") if target.l == target.h else Q("1e-21")
        )
        assert u.inside(Q("4.8"), Q("5.3"))
        return m, u, c

    m, u, a = pair(old.num(0), old.num(0))
    M, U, b = pair(old.num(delta), old.num(0))
    z, r, c = pair(old.num(delta), u - U)
    if delta:
        assert (z - m + delta).l > 0 and (M - z).l > 0 and (m + delta - M).l > 0
    assert (m - 2 * delta).l > old.num(Q("39.75")).h and (m + 2 * delta).h < old.num(
        Q("41.125")
    ).l
    return {
        "delta": str(delta),
        "bounds": [a, b, c],
        "origins": [t.report(16) for t in (m - delta, M, m + delta, z)],
        "widths": [v.report(16) for v in (u, U, u - U, U - r)],
    }


def run():
    control = old.read("movement_pascal", 60)
    with TemporaryDirectory() as d:
        exe = Path(d) / "check"
        check_output(
            [
                "g++",
                "-std=c++17",
                "-O3",
                "-ffp-contract=off",
                Path(__file__).with_suffix(".cpp"),
                "-o",
                exe,
            ]
        )
        data = check_output([exe], text=True).splitlines()
    events = [list(map(int, r.split()[1:])) for r in data[:3]]
    pieces = []
    for r in data[3:]:
        mode, n, c, g, *d = map(int, r.split())
        assert c < 10**8 and g > 0 and len(d) == 28
        pieces.append([mode, n, c, g, [d[j : j + 2] for j in range(0, len(d), 2)]])
    assert len(pieces) == 5
    prices = [shifted(Q(1, y)) for y in (100, 32, 16)]
    return {
        "isolations": events,
        "charts": pieces,
        "prices": prices,
        "old": control["rectangle"],
    }


if __name__ == "__main__":
    p = ArgumentParser()
    p.add_argument("--out", required=True, type=Path)
    p.parse_args().out.write_text(json.dumps(run(), indent=2) + "\n")
