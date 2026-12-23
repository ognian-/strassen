"""Simultaneous recolouring of distinct parents."""

from ..fortyfive.rdic import run as recolor


def run(times, inputs):
    return recolor(times, inputs, coupled=True)
