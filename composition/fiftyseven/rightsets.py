"""Replay the small LVII return tests independently of the campaign runner."""

import argparse
import importlib
import json
from pathlib import Path
from time import perf_counter

from ..fiftysix._output import render

OUT = (
    Path(__file__).resolve().parents[2] / "artifacts" / "campaign57" / "rightsets.json"
)
PANELS = ("fold", "service", "marks", "matrix", "rank", "eml")


def read(key, year=56):
    return json.loads(
        (OUT.parent.parent / f"campaign{year}" / f"{key}.json").read_text()
    )


def run(times=None, inputs=None):
    task = {}
    for k in PANELS:
        start = perf_counter()
        m = importlib.import_module(f"{__package__}.rightsets_{k}")
        task[k] = m.run()
        if times is not None:
            times[k] = perf_counter() - start
    return json.loads(json.dumps(task))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--write", action="store_true")
    parser.add_argument("--output", type=Path, default=OUT)
    parser.add_argument("panels", nargs="*")
    args = parser.parse_args()
    saved = {} if args.write else json.loads(args.output.read_text())
    for k in args.panels or PANELS:
        assert k in PANELS
        m = importlib.import_module(f"{__package__}.rightsets_{k}")
        raw = m.run()
        result = json.loads(json.dumps(raw))
        if args.write:
            saved[k] = result
        else:
            assert saved[k] == result, k
        print(k, "OK")
    if args.write:
        assert set(saved) == set(PANELS)
        args.output.write_text(render(saved) + "\n")


if __name__ == "__main__":
    main()
