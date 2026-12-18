"""Campaign VI. Print one exact panel. Timing is optional and kept separate."""

import argparse
import json
from pathlib import Path

from .campaign4b import _encode
from .six import boxes, contact, geometry, matrix, overlap, transfer, walsh, yields

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaign6"


def report_json(result):
    """Keep short wire vectors and candidate records on one line for review."""

    def layout(value, indent):
        flat = json.dumps(value)
        if len(flat) <= 200 or not isinstance(value, (list, dict)):
            return flat
        pad = indent + "  "
        if isinstance(value, dict):
            lines = [json.dumps(key) + ": " + layout(item, pad) for key, item in value.items()]
            left, right = "{", "}"
        else:
            lines = [layout(item, pad) for item in value]
            left, right = "[", "]"
        return left + "\n" + pad + (",\n" + pad).join(lines) + "\n" + indent + right

    return layout(json.loads(json.dumps(result, default=_encode)), "")


def run(panel, cache=None, evidence=None, inputs=ARCHIVE, times=None):
    if times is None:
        times = {}

    def read(name):
        return json.loads((Path(inputs) / (name + ".json")).read_text())

    if panel == "matrix":
        return matrix.run(cache)
    if panel == "contact":
        return contact.run()
    if panel == "compiler":
        return overlap.run(cache)
    if panel == "geometry":
        return geometry.run(cache, read("compiler"), evidence)
    if panel == "boxes":
        return boxes.run(cache, read("matrix"), times)
    if panel == "walsh":
        return walsh.run(times)
    if panel == "polynomials":
        return yields.run(times)
    if panel == "transfer":
        return transfer.run(times)
    raise ValueError("unknown experiment")


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "panel",
        choices=(
            "matrix",
            "contact",
            "compiler",
            "geometry",
            "boxes",
            "walsh",
            "polynomials",
            "transfer",
        ),
    )
    parser.add_argument("--cache", help="Campaign I cache of verified JKU hosts")
    parser.add_argument("--evidence", type=Path, help="read-only poly_complex evidence directory")
    parser.add_argument("--inputs", type=Path, default=ARCHIVE, help="matrix and compiler reports")
    parser.add_argument("--seconds", type=Path, help="separate observational timing file")
    args = parser.parse_args()
    times = {}
    result = run(args.panel, args.cache, args.evidence, args.inputs, times)
    if args.seconds:
        args.seconds.write_text(json.dumps(times, indent=2) + "\n")
    print(report_json(result))
