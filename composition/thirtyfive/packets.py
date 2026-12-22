from ..thirtyfour._packets import exact
from concurrent.futures import ProcessPoolExecutor


def one(job):
    x, y, v = job
    learn = {}
    r = [exact(x, y, v, learn=learn, reverse=rev) for rev in [False, True]]
    return [job, r, list(learn.items())[:25]]


def run(times, inputs):
    with ProcessPoolExecutor(4) as pool:
        return list(
            pool.map(one, [(x, y, v) for x, y in [(2, 256), (256, 2)] for v in [0, 1]])
        )
