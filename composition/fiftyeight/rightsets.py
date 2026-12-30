"""Installed rights in the presence of losses, corruption and shared commands."""

from ._rightsets_clients import screen
from ._rightsets_fold import panels
from ._rightsets_service import cuts, steer, stock


def run(times, inputs):
    result, E = screen()
    assert [row[2] for row in result] == [1, 1, 2]
    attempts = stock()
    assert all(t and None not in t for *_, t in attempts["plans"])
    return {
        "witness": [E, result],
        "primes": attempts,
        "steering": steer(),
        "execution": cuts(),
        "fold": panels(),
    }
