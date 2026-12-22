"""Drop the B-owner condition on the extra slot and relax chronology."""

from .readers import schedule


def run(times, inputs):
    return schedule(True)
