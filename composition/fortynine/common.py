"""Read-only prior evidence."""

from ..fortyseven.common import past

__all__ = ["old", "past"]


def old(name):
    return past(48, name)
