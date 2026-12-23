"""Reconstruct the register from the archived plans and reports. No sibling required."""

from ..frontier import ROOT, ROW, identifiers


def records(path):
    names = identifiers(path)
    return {
        m[1]: (n, m[2], m[3])
        for n, line in enumerate(path.read_text().splitlines(), 1)
        if (m := ROW.fullmatch(line)) and m[1] in names
    }


def run():
    trail = {}
    for number in range(22, 48):
        for suffix in ("_plan", ""):
            path = ROOT / f"campaign{number}{suffix}.md"
            for name, (line, *_) in records(path).items():
                trail.setdefault(name, []).append(f"{path.name}#L{line}")
    return trail
