"""Collect every candidate prefix below the previous common upper bound."""

from concurrent.futures import ProcessPoolExecutor
from .representations import scan


def collect(z):
    return scan({}, None, 303 - z, [z])["orders"][z]


def run(times, inputs):
    with ProcessPoolExecutor(3) as pool:
        return dict(zip(range(3, 6), pool.map(collect, range(3, 6)), strict=True))
