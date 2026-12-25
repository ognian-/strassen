"""Upper certificates working even in total ignorance of the posted table."""

from . import _refresh


def run(times, inputs):
    return {
        k: _refresh.run(inputs, safe, False)
        for k, safe in (("cleanor", True), ("dirtyor", False))
    }
