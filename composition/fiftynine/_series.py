"""Replay a selected ordered list in a single process, with timings outside the archive."""

import argparse
from pathlib import Path
from time import perf_counter

from .. import campaign59 as campaign


def execute(selected, destination, compare, inputs=None):
    if not __debug__:
        raise RuntimeError("replay requires assertions")
    if len(set(selected)) != len(selected):
        raise ValueError("duplicate panel")
    if destination.resolve() == campaign.ARCHIVE.resolve():
        raise ValueError("choose a separate destination")
    destination.mkdir(exist_ok=True, parents=True)
    inputs = inputs or destination
    for name in selected:
        print("run", name, flush=True)
        for k in campaign.REQUIRES.get(name, ()):
            if not (inputs / (k + ".json")).is_file():
                raise FileNotFoundError(f"{name} requires {k}")
        start = perf_counter()
        times = {}
        report = campaign.run(name, times, inputs)
        times["total"] = perf_counter() - start
        result = (campaign.render(report) + "\n").encode()
        key = name + ".json"
        (destination / key).write_bytes(result)
        (destination / (name + ".time")).write_text(campaign.report_json(times) + "\n")
        if compare and result != (campaign.ARCHIVE / key).read_bytes():
            raise ValueError("different results for " + name)
        print("verified" if compare else "saved", name, flush=True)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("destination", type=Path)
    parser.add_argument("--compare", action="store_true")
    parser.add_argument("--inputs", type=Path)
    parser.add_argument("panels", nargs="+", choices=campaign.PANELS)
    args = parser.parse_args()
    execute(args.panels, args.destination, args.compare, args.inputs)


if __name__ == "__main__":
    main()
