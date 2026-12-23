"""Fix the second read to reset, or require it to defer."""

from .marks import m, control, ThreadPoolExecutor, solve


def run(times, inputs):
    _, games = m.m.prepare()
    base = control("marks")
    jobs = [(k, 1, games, base["rows"], d) for k in (2, 3) for d in (0, 1)]
    with ThreadPoolExecutor(2) as pool:
        return [row for part in pool.map(solve, jobs) for row in part]
