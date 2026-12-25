"""Fresh physical streams for the late-disagreement prediction."""

from ..fortythree.policies import execution

PRE = [(64000, 43), (66000, 47), (68000, 53), (70000, 59), (72000, 61)]


def run(times, inputs):
    result = []
    for start, h in PRE:
        data = execution({}, start, stride=h)
        assert [x["seed"] for x in data["rows"]] == [start + h * j for j in range(24)]
        result.append([h, data["rows"], data["held"]])
    return result
