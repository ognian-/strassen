"""Check that each successive scope and report retains all earlier identifiers."""

import argparse
import re
from pathlib import Path

from .campaign21 import PANELS

ROOT = Path(__file__).resolve().parent
DISCLOSURE = "## Research omissions and constraints"
CATEGORIES = (
    "Policy restrictions",
    "Interrupted investigations",
    "Mathematical obstacles",
    "Technical limitations",
    "Scope deviations",
)
DOCUMENT = re.compile(r"campaign(?P<retro>R?)(?P<number>[0-9]+)(?P<plan>_plan)?\.md")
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


def check_disclosure(path):
    """Check structure only. The authors must reconcile the entries with the plan."""
    # A commented-out section or a fenced example of the template cannot
    # serve as the actual disclosure.
    visible = re.sub(r"<!--.*?(?:-->|\Z)", "", path.read_text(), flags=re.DOTALL)
    lines = []
    fence = ""
    for line in visible.splitlines():
        if fence:
            if re.fullmatch(rf" {{0,3}}{fence[0]}{{{len(fence)},}}\s*", line):
                fence = ""
        elif m := re.match(r"^ {0,3}(`{3,}|~{3,})", line):
            fence = m[1]
        elif not line.startswith(("    ", "\t")):
            lines.append(line.strip())
    if lines.count(DISCLOSURE) != 1:
        raise ValueError(f"{path.name} requires one {DISCLOSURE}")
    tail = lines[lines.index(DISCLOSURE) + 1 :]
    if any(re.match(r"^#{1,2}(?:\s|$)", t) for t in tail):
        raise ValueError(f"{path.name} must end with {DISCLOSURE}")
    heads = [i for i, t in enumerate(tail) if t.startswith("### ")]
    if [tail[i][4:].strip() for i in heads] != list(CATEGORIES):
        raise ValueError(f"{path.name} needs all five disclosure categories in order")
    for i, j in zip(heads, heads[1:] + [len(tail)]):
        if not any(t.strip() for t in tail[i + 1 : j]):
            raise ValueError(f"{path.name} leaves {tail[i]} empty")


def check(directory=ROOT, draft=None, *, report=False):
    """Treat new rows in either a plan or a report as inherited from then on."""
    documents = {}
    for path in directory.glob("campaign*.md"):
        m = DOCUMENT.fullmatch(path.name)
        if m and int(m["number"]) >= 22:
            documents[int(m["number"]), bool(m["retro"]), not m["plan"]] = path
    # Campaign R is the retrospective between XLVII and XLVIII.
    for is_report, suffix in ((False, "_plan"), (True, "")):
        path = directory / f"campaignR{suffix}.md"
        if path.is_file():
            documents[47, True, is_report] = path
    if (22, False, False) not in documents:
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
        m = DOCUMENT.fullmatch(path.name)
        if (m and int(m["number"]) >= 52 and not m["plan"]) or (
            report and draft is not None and path.resolve() == draft.resolve()
        ):
            check_disclosure(path)
        result.append((path.name, len(required), len(current - required)))
        required.update(current)
    return result


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument(
        "draft", type=Path, nargs="?", help="Optional additional Markdown handoff"
    )
    parser.add_argument(
        "--report",
        action="store_true",
        help="Require a closing disclosure on the draft",
    )
    args = parser.parse_args()
    if args.report and not args.draft:
        parser.error("--report needs a draft")
    try:
        for name, kept, added in check(draft=args.draft, report=args.report):
            print(f"{name} retains {kept}, adds {added}, covers {kept + added}")
    except ValueError as exc:
        parser.error(str(exc))
