"""Two arbitrary exchanges on the LV frozen word."""

from ._twominor import words


def run(times, inputs):
    return words(times, "frozen")
