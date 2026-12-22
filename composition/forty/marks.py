"""Enumerate compulsory prefetch masks for both lifetimes."""

from ..thirtythree import marks as m
from ..thirtyseven.common import get
from pathlib import Path
from tempfile import TemporaryDirectory
from subprocess import check_output


from .common import get as control, past
from concurrent.futures import ThreadPoolExecutor


def solve(job):
    skip, lifetime, games, known = job
    h, r = 4, 3
    rows = []
    with TemporaryDirectory() as d:
        path = Path(d)
        (path / "base_marks.hpp").write_text(
            Path(m.m.prior.__file__)
            .with_suffix(".cpp")
            .read_text()
            .split("int main()")[0]
        )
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

            bounds = [
                min(
                    z
                    for t, span, h_, r_, f_, b, z, w in known
                    if t & skip == t and span == lifetime and b == rent and f_ == f
                )
                for rent in [-1, 0]
            ]
            text = [
                "1",
                *m.m.encode([games[i]]).splitlines()[1:],
                f"{r} {h} {f} {v} {bounds[0]} {bounds[1]}",
            ]
            for rent, line in enumerate(
                check_output([exe], text=True, input="\n".join(text)).splitlines(),
                -1,
            ):
                z, n, *w = map(int, line.split())
                assert z > 0
                if z != -1:
                    assert (
                        len(w) == n
                        and m.replay(games[i], h, f, w, 2, rent, lifetime + 1, r)[0]
                        == z
                    )
                rows.append([skip, lifetime, h, r, f, rent, z, w])
    return rows


def run(times, inputs):
    _, games = m.m.prepare()
    base = control("marks")
    jobs = [
        (s, span, games, base)
        for s in (6, 3, 5, 9, 10, 12, 7, 11, 13, 14)
        for span in (1, 2)
    ]
    with ThreadPoolExecutor(5) as pool:
        rows = base + [row for part in pool.map(solve, jobs) for row in part]
    rows.extend([[15, *r] for r in past(37, "marks") if r[1:3] == [4, 3]])
    prices = {(15 - s, span, f, b): z for s, span, h, r, f, b, z, w in rows}
    assert len(prices) == 256
    result = []
    for f in range(1, 5):
        for b in (-1, 0):
            win = [s for s in range(16) if prices[s, 1, f, b] > prices[s, 2, f, b]]
            result.append(
                [
                    f,
                    b,
                    win,
                    [s for s in win if not any(t != s and t & s == t for t in win)],
                ]
            )
            for s in range(16):
                for t in range(16):
                    if s & t == s:
                        for span in [1, 2]:
                            assert prices[s, span, f, b] <= prices[t, span, f, b]
    return dict(rows=sorted(rows), minimal=result)
