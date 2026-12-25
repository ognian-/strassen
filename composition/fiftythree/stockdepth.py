"""Minimum number of auxiliary openings over all index-one repairs."""

from itertools import combinations
from subprocess import check_output
from tempfile import TemporaryDirectory

from .stock import Language, build, stock


def run(times, inputs):
    result = {}
    words = []

    def visit(T, k, bank, near):
        if k == 1:
            words.append(tuple(T))

    def audit(bank, near, selector):
        language = Language(bank.live, bank.sealed | {bank.G, bank.Z}, near)
        cases = [(t, *x) for t in words for x in language.openings(t, 1)]
        T, j, w, v, h = cases[0]
        assert len(cases) == 45 and {
            (u[:6], pos, p, x, z) for u, pos, p, x, z in cases
        } == {(T[:6], 2, w, v, h)}
        assert j == 2
        a, b = T[6:8]
        assert {(u.index(a), u.index(b)) for u, *_ in cases} == set(
            combinations(range(6, 16), 2)
        )
        assert {tuple(op for op in u[6:] if op not in (a, b)) for u, *_ in cases} == {
            T[8:]
        }
        D = language.dump(T, 1, w, v)
        with TemporaryDirectory() as d:
            roots = check_output([build(d, "checkpoints")], input=D + "-1\n", text=True)
            assert len(roots.splitlines()) == 103
            solver = build(d, "depth")
            for r in (20, 21, 23):
                lines = check_output(
                    [solver], input=D + f"{2 * r}\n" + roots, text=True
                ).splitlines()
                layers = []
                for s in lines[:-1]:
                    tag, z, _, k, _, n, _, e, x, _, m, _, p, _, u = s.split()
                    assert tag == "d" and int(z) == 21 + len(layers)
                    layers.append(list(map(int, (z, k, n, e, x, m, p, u))))
                tag, total, *counts = lines[-1].split()
                by_stage = [list(map(int, pair.split("="))) for pair in counts]
                assert tag == "DONE" and layers[-1][0] == 2 * r
                assert (
                    int(total)
                    == sum(y for x, y in by_stage)
                    == sum(s[1] for s in layers)
                )
                result[str(r)] = {"layers": layers, "classes": by_stage}

    stock.run(times, inputs, visit, normalize=True, audit=audit)
    return result
