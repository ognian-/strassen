"""Minimum number of paid changes on the original tree and over all legal trees."""

from fractions import Fraction
from pathlib import Path
from subprocess import PIPE, Popen, check_output
from tempfile import TemporaryDirectory

from ..fortyeight.marks import get, m
from ._warm import reroute, scan

# Four questions. At most three exceptions on one question (two new
# warm entries and a waiver, or an immediate release and a waiver).
RATES = sorted({Fraction(p, q) for p in range(19) for q in range(1, 13)} | {19})
BASE = (-1, -1, -1, -1, -1, -1, 0)


def locate(solve):
    """Integer slack divided by exception count. Monotonicity closes gaps."""
    seen = {}

    def test(i):
        if i not in seen:
            seen[i] = solve(RATES[i])
        return seen[i][0]

    def visit(i, j):
        a, b = test(i), test(j)
        assert all(y < 0 or 0 <= x <= y for x, y in zip(a, b, strict=True))
        if a == b or j <= i + 1:
            return
        x = i + 1
        if test(x) == b:
            return
        mid = max(x, (i + j) // 2)
        visit(x, mid)
        visit(mid, j)

    p = 0
    for h in range(1, 20):
        q = RATES.index(h)
        visit(p, q)
        if test(q) == BASE:
            break
        p = q
    assert test(q) == BASE
    result = []
    for i in sorted(seen):
        row, proof = seen[i]
        if result and result[-1][1] == row:
            result.pop()
        result.append([str(RATES[i]), row, proof])
    result[-1][0] = "infinity"
    return result, [[str(RATES[i]), seen[i][0]] for i in sorted(seen)]


def frozen(game, seq, mode, fee):
    _rows, w = reroute(game, seq, mode, fee)
    out = tuple(z[0][1] if z else -1 for z in w)
    paths = []
    for i, r in enumerate(w):
        if r and (not i or out[i] != out[i - 1]):
            (a, _b), count, proof, t = r
            assert a == i
            paths.append([i, count, str(proof[0]), proof[-1], t])
    return out, paths


def global_price(game, proc, mode, fee):
    p, q = fee.numerator, fee.denominator
    print(mode, p, q, file=proc.stdin, flush=True)
    opt = []
    paths = []
    for j in range(7):
        a, b, c, i, n, *t = map(int, proc.stdout.readline().split())
        assert (a, b, c, i) == (mode, p, q, j)
        assert bool(t) == (n >= 0 and (not opt or n != opt[-1]))
        if t:
            proof, tree = scan(game, t, fee)
            h, k, e, events, edits = proof
            assert (
                h <= 18
                and (k, e) == (i, n)
                and not any(m & ~mode for *_, m, u in edits)
            )
            paths.append([i, len(tree), str(h), events, edits, t])
        opt.append(n)
    return tuple(opt), paths


def run(times, inputs):
    game = m.prepare()[1][14]
    seq = get("marks")[-1][1][-1][-1]
    direct, t = scan(game, seq)
    assert direct[:3] == (18, 6, 0)
    fixed = {}
    total = {}
    with TemporaryDirectory() as d:
        path = Path(d)
        header = (
            Path(m.prior.__file__)
            .with_suffix(".cpp")
            .read_text()
            .split("int main()")[0]
        )
        (path / "base_marks.hpp").write_text(header)
        exe = path / "marks"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-march=native",
                "-I",
                d,
                Path(__file__).with_name("renewals.cpp"),
                "-o",
                exe,
            ]
        )
        with Popen([exe], stdin=PIPE, stdout=PIPE, text=True) as proc:
            proc.stdin.write(m.encode([game]) + "\n")
            for mode in (0, 1, 4, 2, 7, 3, 5, 6):
                fixed[str(mode)] = locate(
                    lambda fee, mode=mode: frozen(game, seq, mode, fee)
                )
                total[str(mode)] = locate(
                    lambda fee, mode=mode: global_price(game, proc, mode, fee)
                )
            proc.stdin.close()
            assert proc.wait() == 0
    return {"direct": [len(t), direct], "fixed": fixed, "full": total}
