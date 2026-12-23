"""Check that each successive scope and report retains all earlier identifiers."""

import argparse
import re
from pathlib import Path

from .campaign21 import PANELS

ROOT = Path(__file__).resolve().parent
DOCUMENT = re.compile(r"campaign([0-9]+)(_plan)?\.md")
ROW = re.compile(r"^\|\s*`([a-z][a-z0-9-]*)`\s*\|\s*(.+?)\s*\|\s*(.+?)\s*\|\s*$")


def identifiers(path):
    ids = set()
    register = False
    for line in path.read_text().splitlines():
        if not line.startswith("|"):
            register = False
        if line.startswith("| ID |"):
            register = True
        if not register:
            continue
        match = ROW.fullmatch(line)
        if not match:
            continue
        name, assignment, check = match.groups()
        if name in ids:
            raise ValueError(f"{path.name} repeats {name}")
        if not assignment.strip() or not check.strip():
            raise ValueError(f"{path.name} has an empty field for {name}")
        ids.add(name)
    return ids


def check(directory=ROOT, draft=None):
    """Treat new rows in either a plan or a report as inherited from then on."""
    documents = {}
    for path in directory.glob("campaign*.md"):
        m = DOCUMENT.fullmatch(path.name)
        if m and int(m[1]) >= 22:
            documents[int(m[1]), m[2] is None] = path
    # Campaign R is the retrospective between XLVII and XLVIII.
    for report, suffix in ((False, "_plan"), (True, "")):
        path = directory / f"campaignR{suffix}.md"
        if path.is_file():
            documents[47, True, report] = path
    if (22, False) not in documents:
        raise ValueError("Missing campaign22_plan.md")
    required = set(PANELS)
    result = []
    paths = [documents[k].resolve() for k in sorted(documents)]
    if draft is not None and draft.resolve() not in paths:
        paths.append(draft)
    for path in paths:
        current = identifiers(path)
        missing = required - current
        if missing:
            raise ValueError(f"{path.name} omits {', '.join(sorted(missing))}")
        result.append((path.name, len(required), len(current - required)))
        required.update(current)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("draft", type=Path, nargs="?", help="Optional additional Markdown handoff")
    try:
        for name, kept, added in check(draft=parser.parse_args().draft):
            print(f"{name} retains {kept}, adds {added}, covers {kept + added}")
    except ValueError as exc:
        parser.error(str(exc))
