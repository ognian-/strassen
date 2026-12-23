from ..fortythree import exchange


def run(times, inputs):
    panel = exchange.run(times, inputs, 32, "fortyfour")
    for tag, k, b, stage in panel:
        for row in stage:
            if len(row) > 3 and row[3]:
                for _, _, case, path in row[3][-2:]:
                    assert all(i != j for i, j in zip(path, path[2:]))
    return panel
