"""Run the three earlier interrupted questions with a common bounded budget."""

from pathlib import Path
from tempfile import TemporaryDirectory

from ..fiftyseven import shallow as s
from ..fiftyseven._queries import batch

BUDGET = 40_000_000


def attempt():
    with TemporaryDirectory() as h:
        f = s.compile_solver(h, "_highroute", Path(s.__file__).parents[1] / "fiftysix")
        print(s.it.inquiry(8, f, [(11, 0, 35, BUDGET)]), flush=True)
        print(
            list(s.decode(8, s.compile_solver(h), [(11, 64, 42, BUDGET)])), flush=True
        )
        _, words, _ = s.inputs_for_five()
        print(
            list(batch(h, s.representatives(words, 6), [(6, 36, 2, 13, BUDGET, 1)])),
            flush=True,
        )


if __name__ == "__main__":
    attempt()
