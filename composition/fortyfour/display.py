from math import floor

from ..fortythree import display


def run(times, inputs):
    out = display.run(times, inputs, True)
    result = []
    for tag, _, _, proof in out:
        for t in (0, 12):
            times_by_mode = [
                [w for mode, s, _, w in times[tag] if mode == k and s == t]
                for k in (0, 1)
            ]
            diff = (sum(times_by_mode[0]) - sum(times_by_mode[1])) / 2
            result.append(
                [
                    tag,
                    t,
                    proof,
                    times_by_mode,
                    floor(times["startup"] / diff) + 1 if diff > 0 else None,
                ]
            )
    return [times["startup"], result]
