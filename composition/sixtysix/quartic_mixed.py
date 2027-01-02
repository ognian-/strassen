"""LXVI. Mixed detector losses. Reuse the LXIII elimination and its proof."""

import json
import subprocess
from pathlib import Path
from tempfile import TemporaryDirectory

from ._write import emit


def run():
    with TemporaryDirectory() as work:
        exe = Path(work) / "mixed"
        src = Path(__file__).with_suffix(".cpp")
        subprocess.run(
            ["g++", "-std=c++20", "-Wno-return-type", "-O1", str(src), "-o", str(exe)],
            check=True,
        )
        return json.loads(subprocess.check_output([exe], text=True))


if __name__ == "__main__":
    emit(run)
