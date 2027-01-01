"""Shared serialization and archive access for the LXI calibration panels."""

import argparse
import json
from pathlib import Path


def old(i, name):
    return json.loads(
        (
            Path(__file__).resolve().parents[2] / f"artifacts/campaign{i}/{name}.json"
        ).read_text()
    )


def save(result):
    parser = argparse.ArgumentParser()
    parser.add_argument("--out", type=Path, required=True)
    parser.parse_args().out.write_text(
        json.dumps(result, sort_keys=True, separators=(",", ":")) + "\n"
    )
