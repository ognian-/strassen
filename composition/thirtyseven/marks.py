"""Pay at renewal after one or two future resets."""

from ..thirtythree import marks as m
from .common import get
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
        for lifetime in (1, 2):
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
                    Path(m.__file__).with_name("retention.cpp"),
                    "-o",
                    exe,
                ]
            )
            for i, depth, f, _, v, plans in get("marks"):
                if i != 14:
                    continue
                for h, r in [(3, 1), (3, 2), (4, 2), (4, 3)]:
                    text = [
                        "1",
                        *m.m.encode([games[i]]).splitlines()[1:],
                        f"{r} {h} {f} {v} 26 26",
                    ]
                    for rent, line in enumerate(
                        check_output(
                            [exe], text=True, input="\n".join(text)
                        ).splitlines(),
                        -1,
                    ):
                        z, n, *w = map(int, line.split())
                        if z != -1:
                            assert (
                                len(w) == n
                                and m.replay(
                                    games[i], h, f, w, 2, rent, lifetime + 1, r
                                )[0]
                                == z
                            )
                        if h == 3 and r == 2:
                            assert z == plans[rent + 1][0]
                        rows.append([lifetime, h, r, f, rent, z, w])
    return rows
