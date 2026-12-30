"""A tighter line bound for arbitrary bytes, hidden rival and one extra byte."""

import os
from pathlib import Path
from subprocess import check_call
from tempfile import TemporaryDirectory

from ..fiftyseven import _runio, zerofour


def run(times, inputs):
    # The optional compiler directory lets independent traversals use the
    # same binary. A source comparison guards against a stale local build.
    folder = Path(_runio.__file__).parent
    with TemporaryDirectory() as tmp:
        target = Path(os.environ.get("PREVIEW_COMPILER_DIR", tmp))
        target.mkdir(parents=True, exist_ok=True)
        sources = (folder / "_runprice.cpp", folder / "_runupper.hpp")
        build = b"".join(w.read_bytes() for w in sources)
        check = target / "previewprice.source"
        exe = target / "previewprice"
        if not (exe.exists() and check.exists() and check.read_bytes() == build):
            check_call(
                ["g++", "-std=c++20", "-O1", "-march=native", sources[0], "-o", exe]
            )
            check.write_bytes(build)
        rows = _runio.jobs(
            exe, _runio.L, [[1, 1, 0, 0, 100, 369, 32, 0, 1500, 0, 1000]]
        )[0]
    value = zerofour.ceiling(rows, 1, 100, 369, 0, 1000)
    assert value["bound"] == "369/100" and value["closure"] == [18, 30]
    return value
