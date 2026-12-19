"""Replay the binary criterion before the Sage number field certificate."""

from pathlib import Path
import json
import subprocess
import os
from ..seventeen.fox import reduction


def run(times, inputs):
    reduction()
    return json.loads(
        subprocess.check_output(
            ["sage", str(Path(__file__).with_name("descent.py"))],
            env=dict(os.environ, PYTHONPATH=str(Path(__file__).resolve().parents[2])),
            text=True,
        )
    )
