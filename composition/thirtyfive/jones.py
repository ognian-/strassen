from ..twentynine.jones import search


def run(times, inputs):
    return search(times, 192, 50000000, (0, 1, 2, 4, 6, 7))
