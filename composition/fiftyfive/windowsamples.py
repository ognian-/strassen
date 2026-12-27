"""Fresh strides for the frozen execution rule. All thirteen dates are costed."""

from ..fiftyfour.latepilot import levels
from ..fortythree.policies import execution

PRE = [(85000 + 2500 * i, h) for i, h in enumerate((67, 71, 73, 79, 83))]


def run(times, inputs):
    result = []
    seen = set()
    for start, h in PRE:
        data = execution({}, start, stride=h)
        for j, (row, held) in enumerate(zip(data["rows"], data["held"], strict=True)):
            assert row["seed"] == held[0] == start + j * h and held[0] not in seen
            seen.add(held[0])
            assert held[-1] == [v[0] for v in levels(row)]
        result.append([h, data["rows"], data["held"]])
    assert len(seen) == 120
    return result
