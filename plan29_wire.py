#!/usr/bin/env python3
"""Fail-closed artifact-plus-repository replay command for Plan 29."""

from __future__ import annotations

import argparse
import json
from pathlib import Path

from plan29_check import check_plan29_artifact


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("artifact", type=Path)
    arguments = parser.parse_args()
    result = check_plan29_artifact(arguments.artifact)
    print(json.dumps(result, sort_keys=True, separators=(",", ":")))


if __name__ == "__main__":
    main()


__all__ = ["check_plan29_artifact"]
