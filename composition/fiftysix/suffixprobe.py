"""Parity-conditioned native replay and the additional fitted direction."""

from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from . import _countplanes as p

WIDE = ((0, (1, 16, 60)), *p.MASKS)


def data(stop, planes):
    return f"{len(planes)}\n" + "".join(
        " ".join(map(str, row)) + "\n"
        for i in range(89, stop + 1)
        for row in p.vectors(i, planes)
    )


def native(start, stop, menus=(p.MASKS,), *, stream=False):
    if not 89 <= start <= stop <= 224:
        raise ValueError("outside the certified arithmetic range")
    results = []
    with TemporaryDirectory() as d:
        path = Path(d) / "counts"
        check_call(
            [
                "g++",
                "-O3",
                "-std=c++20",
                "-Wall",
                Path(__file__).with_name("countsuffix.cpp"),
                "-o",
                path,
            ]
        )
        for planes in menus:
            assert planes in (p.MASKS, WIDE)
            source = data(stop, planes)
            cmd = [path, str(start), str(stop)]
            if stream:
                text = Path(d) / "forms"
                text.write_text(source)
                with text.open() as f:
                    check_call(cmd, stdin=f)
                continue
            raw = check_output(cmd, input=source, text=True)
            rows = [list(map(int, row.split())) for row in raw.splitlines()]
            assert [r[0] for r in rows] == list(range(start, stop + 1))
            for _, calls, filtered, passed in rows:
                assert calls == 1 + 3 * passed and passed <= filtered <= calls
            results.append(rows)
    return results


def run(times, inputs):
    a, b = native(179, 200, (p.MASKS, WIDE))
    assert all(v[1] <= u[1] for u, v in zip(a, b, strict=True))
    return {"original": a, "fitted": b}
