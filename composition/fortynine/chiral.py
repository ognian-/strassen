from ..fortyeight.chiral import solve


def run(times, inputs):
    return [[x, d, solve((2,), 4, 0, (x, d))] for x in (0, 1) for d in (1, 4, 9, 17)]
