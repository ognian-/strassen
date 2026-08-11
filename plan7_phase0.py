#!/usr/bin/env python3
"""Replay the Plan-7 Phase-0 controls and the first block-26 descent layer."""

from __future__ import annotations

import argparse
import json
from typing import Sequence

from plan7_records import phase0_manifest, verify_plan6_baseline
from u3_move_descent import phase0_block26_layer


def main(argv: Sequence[str] | None = None) -> int:
    parser = argparse.ArgumentParser(description=__doc__)
    commands = parser.add_subparsers(dest="command", required=True)
    commands.add_parser("manifest", help="print the frozen Phase-0 declarations")
    baseline = commands.add_parser(
        "baseline", help="verify the exact Plan-6 100,000-node control"
    )
    baseline.add_argument(
        "--fixture-only", action="store_true",
        help="reconstruct the frozen cursor without rerunning its 100,000-node prefix",
    )
    commands.add_parser(
        "block26-layer",
        help="traverse and independently gate the frozen one-atom block-26 layer",
    )
    commands.add_parser(
        "check", help="run the full baseline replay and block-26 layer together",
    )
    args = parser.parse_args(argv)

    if args.command == "manifest":
        result = phase0_manifest()
    elif args.command == "baseline":
        result = verify_plan6_baseline(full_replay=not args.fixture_only)
    elif args.command == "block26-layer":
        result = phase0_block26_layer().to_data()
    else:
        baseline_result = verify_plan6_baseline(full_replay=True)
        descent = phase0_block26_layer().to_data()
        result = {
            "schema_version": 1,
            "kind": "plan7_phase0_acceptance",
            "manifest": phase0_manifest(),
            "baseline": baseline_result,
            "block26_move_descent": descent,
            "accepted": (
                baseline_result["exact_counters_and_cursor_reproduced"]
                and descent["work_interval"]["completed_declared_cap_from_root"]
                and descent["counters"]["new_states_admitted"] > 0
            ),
            "production_search_run": False,
        }
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))
    return 0


if __name__ == "__main__":
    raise SystemExit(main())
