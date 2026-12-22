from ._packets import exact


def run(times, inputs):
    # Reorder active starts around the first conflict, keeping
    # the literal memberships intact in four of the five searches.
    return (
        [exact(2, 256, k) for k in (0, 1)]
        + [exact(2, 256, 1, split=True)]
        + [
            exact(2, 256, k, order=(176, 180, 188, 190, 214, 99, 93, 105))
            for k in [0, 1]
        ]
    )
