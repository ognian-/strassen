"""Reprice the two archived LV worker passes and both independent runs."""

import json

from . import _repeat as verifier


def observations(read):
    results = {
        name: verifier.PHYSICAL[name](
            read(name), json.loads(verifier.read(verifier.ARCHIVE, name))
        )
        for name in verifier.PHYSICAL
    }
    q = results["quotes"]
    m = results["mailquotes"]
    p = results["predecessors"]
    return {
        "positive_by_load": [[n, jobs[0][-1], jobs[1][-1]] for n, jobs in q["lengths"]],
        "regret_seconds": [
            [round(row[j] / 1e9, 3) for row in q["policies"]] for j in (3, 5)
        ],
        "delayed_regret_seconds": [round(x[2] / 1e9, 3) for x in m["policies"]],
        "positive_delayed": sum(g > 0 for g in m["gains"]),
        "suffix_milliseconds": [
            [round(sum(g[4][j] for g in run["groups"]) / 1e6, 1) for j in range(7)]
            for run in p
        ],
    }


def all_runs():
    result = []
    for label in "ab":
        result.append(
            observations(
                lambda name, tag=label: json.loads(
                    verifier.read(verifier.REPLAY, name + "." + tag)
                )
            )
        )
    for label in "ab":
        times = json.loads(verifier.read(verifier.VERIFY, label))
        result.append(observations(times.__getitem__))
    return result


if __name__ == "__main__":
    print(verifier.canonical(all_runs()).decode(), end="")
