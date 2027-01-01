"""Reproduce the original and extended mixed-support exclusions and quartic controls."""

import subprocess
import sys
from pathlib import Path

from ._write import emit


def run():
    base = Path(__file__).resolve().parents[1] / "lxii_hodge"
    logs = {}
    for program, check in [
        ("note_check", "replay"),
        ("verify", "degree9"),
        ("ten", "degree10"),
        ("control", "control"),
    ]:
        result = subprocess.check_output(
            [sys.executable, "-B", str(base / (program + ".py"))], cwd=base
        )
        if result != (base / (check + ".txt")).read_bytes():
            raise ValueError(f"{program} differs from the pre-campaign calculation")
        logs[program] = result.decode().splitlines()
    return logs


if __name__ == "__main__":
    emit(run)

