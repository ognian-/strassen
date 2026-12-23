"""Count hull updates, turn tests and lookups per reused history."""

from ..fortythree import slopes


def run(times, inputs):
    out = []
    for n, m, skip, c in slopes.run(times, inputs, True):
        build = c["updates"] + c["turns"]
        saved = c["raw"] - c["tested"] - c["reads"]
        out.append([n, m, skip, c, build // saved + 1 if saved > 0 else None])
    return out
