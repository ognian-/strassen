"""Campaign R. Rebuild all retrospective records or check the committed archive."""

from argparse import ArgumentParser
import json
from pathlib import Path
from .retrospective import (
    analytic,
    coherence,
    cuts,
    dimension,
    gadgets,
    history,
    metric,
    moments,
    observations,
    topology,
    trees,
)

ARCHIVE = Path(__file__).resolve().parents[1] / "artifacts" / "campaignR"
PANELS = {
    mod.__name__.split(".")[-1]: mod.run
    for mod in (
        history,
        coherence,
        cuts,
        moments,
        topology,
        dimension,
        analytic,
        metric,
        gadgets,
        trees,
        observations,
    )
}


def serialize(name):
    return json.dumps(PANELS[name](), indent=2, sort_keys=True, allow_nan=False) + "\n"


def main():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("panels", nargs="*", metavar="PANEL")
    parser.add_argument(
        "--write", action="store_true", help="update requested records in the archive"
    )
    parser.add_argument(
        "--evidence", type=Path, help="optional original Work2 evidence folder"
    )
    args = parser.parse_args()
    if args.evidence:
        from .pascal_routes import verify_evidence

        verify_evidence(args.evidence)
        print("Original Work2 incidence and homology verified")
    for name in args.panels or PANELS:
        if name not in PANELS:
            parser.error(f"unknown panel {name}")
        path = ARCHIVE / f"{name}.json"
        data = serialize(name)
        if args.write:
            path.parent.mkdir(exist_ok=True, parents=True)
            path.write_text(data)
        elif path.read_text() != data:
            raise SystemExit(f"record changed: {path.name}")
        print(name, "written" if args.write else "verified")


if __name__ == "__main__":
    main()
