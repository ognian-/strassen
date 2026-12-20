"""An independent Jones menu spanning both sides of the fixed state cutoff."""

from .comparisons import Random, ascii_lowercase, evaluate, j


def population(seed, n):
    rng = Random(seed)

    def sample(add):
        q = list(j.p.point(0, 0, 11))
        for ch in "wgfbstirvo"[: n - 1 + add]:
            q[ascii_lowercase.index(ch)] += rng.randint(2, 2**48)
        assert sum(map(bool, j.p.constraints(q))) == n + add
        return tuple(q)

    return [sample(0) for _ in range(48)], [sample(1) for _ in range(4)]


def run(times, inputs):
    return evaluate(times, population, range(22200, 22203), range(3, 11))
