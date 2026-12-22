from ..thirtythree import windows


def run(times, inputs):
    return windows.run(times, inputs, range(2032, 2160, 32))
