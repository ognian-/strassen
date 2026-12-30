"""Closed prices at twelve and two adjacent origins at thirteen."""

from tempfile import TemporaryDirectory

from .closing import compile_solver, decode
from .redate import evaluate, it, visible

CASES = [(12, 1, 42, 800_000_000), (13, 33, 42, 700_000_000), (13, 32, 42, 700_000_000)]


def diagnostics(w):
    rows = it.setup(8)[3]
    return {
        "ranks": [evaluate(8, w[j:] + w[:j], rows) for j in range(len(w))],
        "labels": visible(8, w, rows),
    }


def finish(log):
    assert [item["status"] for item in log] == ["attained", "excluded", "excluded"]
    A = log[0]["witness"]
    assert A["index"] == 1 and A["height"] == 12
    return {"runs": log, "shifts": diagnostics(A["word"])}


def run(times, inputs):
    with TemporaryDirectory() as h:
        return finish(list(decode(8, compile_solver(h), CASES)))
