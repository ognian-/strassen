"""Compile one LV observation checker into a temporary directory."""

from pathlib import Path
from subprocess import check_output
from tempfile import TemporaryDirectory


def native(name, args, raw=None):
    with TemporaryDirectory() as d:
        path = Path(d) / name
        check_output(
            [
                "g++",
                "-std=c++20",
                "-O3",
                "-Wall",
                Path(__file__).with_name(name + ".cpp"),
                "-o",
                path,
            ]
        )
        return check_output([path, *args], input=raw, text=True).splitlines()
