from ..fortythree import jones


def run(times, inputs):
    return jones.search(times, 232, 1400000000, (0, 1, 2, 4, 6, 7), True)
