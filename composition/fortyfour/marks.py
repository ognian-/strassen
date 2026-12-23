from ..fortythree import marks as z


def run(times, inputs):
    _, games = z.m.m.prepare()
    base = z.control("marks")
    results = []
    for k in (2, 3):
        waiting = {-1, 0}
        for extra in range(2, 10):
            if not waiting:
                break
            logs = [z.solve((k, 1, games, base["rows"], d), extra) for d in [1, 0]]
            for a, b in zip(*logs):
                if a[2] in waiting:
                    results.append([extra, a, b])
                    if a[4]:
                        waiting.remove(a[2])
    return results
