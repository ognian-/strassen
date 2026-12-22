"""Make prefetch optional at one specified depth for each tag lifetime."""

from ..thirtythree import marks as m
from ..thirtyseven.common import get
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output


def run(times, inputs):
    _, games = m.m.prepare()
    rows = []
    with TemporaryDirectory() as d:
        path = Path(d)
        (path / "base_marks.hpp").write_text(
            Path(m.m.prior.__file__)
            .with_suffix(".cpp")
            .read_text()
            .split("int main()")[0]
        )
        for lifetime, h, r, skip in [
            (span, 4, 3, s) for s in (1, 2, 4, 8, 0) for span in (1, 2)
        ]:
            txt = (
                Path(m.__file__)
                .with_name("retention.cpp")
                .read_text()
                .replace("constexpr int residual = 2;", "constexpr int residual = 1;")
            )
            txt = txt.replace(
                "if (!(a.mask & (p.digit >> 1)))",
                f"if (!({skip} & (1<<(4-d))) && !(a.mask & (p.digit >> 1)))",
            ).replace("if (cap < a.n + 1)", "if (cap < a.n)")
            (path / "run.cpp").write_text(txt)
            exe = path / "marks"
            check_output(
                [
                    "g++",
                    "-std=c++20",
                    "-O3",
                    "-I",
                    d,
                    "-DPAID_TAGS",
                    "-DEXTEND_TAGS",
                    "-DLONG_GAME",
                    *(["-DTWO_RESETS"] if lifetime == 2 else []),
                    "-DRESIDUAL_BOUND",
                    *(["-DREQUIRE_PREFETCH"] if h == 4 else []),
                    path / "run.cpp",
                    "-o",
                    exe,
                ]
            )
            for i, _, f, _, v, _ in get("marks"):
                if i != 14 or f not in range(1, 5):
                    continue

                text = [
                    "1",
                    *m.m.encode([games[i]]).splitlines()[1:],
                    f"{r} {h} {f} {v} {20 + 3 * f} {20 + 3 * f}",
                ]
                for rent, line in enumerate(
                    check_output([exe], text=True, input="\n".join(text)).splitlines(),
                    -1,
                ):
                    z, n, *w = map(int, line.split())
                    if z != -1:
                        assert (
                            len(w) == n
                            and m.replay(games[i], h, f, w, 2, rent, lifetime + 1, r)[0]
                            == z
                        )
                    rows.append([skip, lifetime, h, r, f, rent, z, w])
    return rows
