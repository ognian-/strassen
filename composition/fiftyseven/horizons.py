"""LVII. Generate or verify the nine history, price, and recovery panels."""

import argparse
import json
import time
from pathlib import Path

from ..fiftysix._output import render
from . import (
    horizons_advice,
    horizons_geometry,
    horizons_levels,
    horizons_purchases,
    horizons_rank,
)

TARGET = horizons_geometry.BASE / "horizons.json"
REQUIRES = ("sixturns",)


def run(times=None, inputs=None):
    panels = [
        ("rings", horizons_geometry.centres),
        ("primitive", horizons_geometry.primitive),
        ("loops", horizons_geometry.loops),
        ("frames", horizons_rank.frames),
        ("turns", lambda: horizons_geometry.all_returns(inputs)),
        ("releases", horizons_levels.run),
        ("crosses", horizons_rank.crosses),
        ("rank", horizons_rank.run),
        ("turnover", horizons_purchases.rigidity),
        ("mixed", horizons_purchases.mixed),
        ("advice", horizons_advice.run),
    ]
    values = {}
    for name, build in panels:
        start = time.process_time()
        values[name] = build()
        if times is not None:
            times[name] = time.process_time() - start
    return json.loads(json.dumps(values, sort_keys=True, default=int))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--out", type=Path)
    args = parser.parse_args()
    content = render(run()) + "\n"
    if args.out:
        args.out.write_text(content)
    else:
        assert content == TARGET.read_text()


if __name__ == "__main__":
    main()
