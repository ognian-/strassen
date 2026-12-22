from ..thirtythree import windows


def run(times, inputs):
    return windows.run(times, inputs, range(2800, 2928, 32))
