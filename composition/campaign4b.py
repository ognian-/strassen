"""Campaign IV-B. Run the six linked experiments without writing to either repository."""
import argparse
from collections import Counter
from fractions import Fraction
import json
from pathlib import Path

from . import frames, gamma_geometry, grafts, route_words, steering


def run(panel, cache=None, evidence=None):
    if panel == "geometry":
        return dict(pascal=grafts.graft_panel(), gamma=gamma_geometry.comparison(),
                    work2=route_words.compare(evidence))
    if panel == "prediction":
        return dict(binary=frames.verify(), completion=steering.completion(),
                    lifts=steering.lift_panel())
    if panel == "edits":
        return dict(flips=steering.flip_panel(cache), second=steering.second_panel(cache),
                    windows=steering.window_panel(cache))
    raise ValueError("unknown experiment")


def _encode(x):
    if isinstance(x, Fraction):
        return str(x)
    raise TypeError(type(x).__name__)


def scorecard(directory):
    """Extract exact results from the three reports, omitting long arrays and edit paths."""
    def load(panel):
        return json.loads((Path(directory)/(panel+".json")).read_text())

    geometry = load("geometry")
    gamma = geometry["gamma"]
    for model in ("iid", "unequal", "shared"):
        for stage in ("before", "after"):
            for h in ("2", "3", "4", "8"):
                del gamma[model][stage][h]["gram_cosines"]
    work = geometry["work2"]
    edits = load("edits")
    for panel in ("flips", "second"):
        for row in edits[panel].values():
            records = row.pop("records")
            row["saving_histogram"] = dict(sorted(Counter(r["saving"] for r in records).items()))
    return dict(pascal=geometry["pascal"], gamma=gamma,
                work2=dict(verified=work["verified"], transports=[p["transport"] for p in work["paths"]],
                           deep=work["deep"], native_faces=[x["native_faces"] for x in work["spheres"]]),
                prediction=load("prediction"), edits=edits)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("panel", choices=("geometry", "prediction", "edits", "scorecard"))
    parser.add_argument("--reports", type=Path, default=Path("."),
                        help="location of the three JSON reports for the scorecard")
    parser.add_argument("--cache", help="verified Campaign I corpus for imported hosts")
    parser.add_argument("--evidence", type=Path, help="read-only poly_complex evidence folder")
    args = parser.parse_args()
    data = (scorecard(args.reports) if args.panel == "scorecard"
            else run(args.panel, args.cache, args.evidence))
    print(json.dumps(data, default=_encode, indent=2))
