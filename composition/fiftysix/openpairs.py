"""Two arbitrary exchanges on the LV open word."""

from ._twominor import words


def run(times, inputs):
    return words(times, "open")
