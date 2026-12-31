"""Return the fourth-clade question to all exceptional sides of the raised tariff."""

from collections import Counter
from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory
from unittest.mock import patch

from ..fiftysix.angleseries import cohort, lv
from . import choicesmix as mix
from .choicesangles import blockers, cuts
from .choicesbase import emit


def run():
    panels = {}
    exceptions = mix.run()["exceptions"]
    forced = Counter()
    with patch.object(lv._angles, "choices", return_value=cohort()):
        for j in sorted({z[0] for z in exceptions}):
            for i, (z, w) in enumerate(lv.sectors.read(j)):
                for row in exceptions:
                    if row[:2] != [j, i]:
                        continue
                    mixed = row[-1]
                    forced[row[2], len(w), len(mixed)] += 1
                    if len(mixed) == len(w):
                        continue
                    assert row[2] == 32
                    p, q, *u = z
                    L, R = u[:30], u[30:]
                    (d,) = [t for t in R[3 : 3 + len(w)] if t not in mixed]
                    assert d.bit_count() == 4 and d in L and (R[1] & d) == R[1]
                    assert all(r & d in {0, d} for r in (p, q))
                    panels[j, i] = p, q, d, L, R, mixed
    jobs = [
        " ".join(map(str, [p, q, d, *c]))
        for p, q, d, L, R, _ in panels.values()
        for c in (L, R)
    ]
    with TemporaryDirectory() as td:
        prog = Path(td) / "check"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O2",
                str(Path(__file__).with_suffix(".cpp")),
                "-o",
                str(prog),
            ]
        )
        lines = check_output([str(prog)], input="\n".join(jobs) + "\n", text=True)
    raw = lines.split("-\n")
    assert raw.pop() == ""

    def study(R, d, a, b):
        prices = cuts(R, R.index(d))
        differences = Counter()
        out = []
        for f, g in zip(a.splitlines(), b.splitlines(), strict=True):
            x, first, left = map(int, f.split())
            y, second, right = map(int, g.split())
            assert x == y
            if (x & R[0]) not in (0, R[0]):
                continue
            assert not x & R[1] or x & R[1] == R[1]
            assert left & 1 and right & 1
            mixed = blockers(right & 255, prices)[:2]
            free = blockers(right, prices)[:2]
            if first == second:
                differences[mixed + free] += 1
            out.append((x, first, second, left, right, mixed, free))
        assert len(out) == 30
        return out, sorted(differences.items())

    return {
        "sizes": sorted(forced.items()),
        "tests": [
            [j, h, p, q, d, mixed, L, R, *study(R, d, raw[2 * i], raw[2 * i + 1])]
            for i, ((j, h), (p, q, d, L, R, mixed)) in enumerate(panels.items())
        ],
    }


if __name__ == "__main__":
    emit(run)
