"""Use the same horizon and active cases on each of the two services."""

from ..fortythree import paths


def run(times, inputs):
    return {mode: paths.run(times, inputs, mode) for mode in ("inherit", "via")}
