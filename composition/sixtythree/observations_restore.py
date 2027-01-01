"""Reopen all nine-parent purchases at private price exactly 49."""

from collections import Counter

from ..fiftynine.nine import box, dense, lift
from ..fiftyseven.choicesbase import past
from ._write import emit


def run():
    old = past(59, "nine")
    reps, log = dense()
    hist, passed, rows = lift(reps, 49)
    assert log == old["worker"] and list(map(list, hist)) == old["promoted"]
    assert list(map(list, passed[:-1])) == old["restored"] and passed[-1][0] == 49
    signatures = Counter()
    extra = []
    for j, w, c, U in rows:
        k = sum(c)
        nonessential = sum(not (box(p) & U) for p in w)
        signatures[k, nonessential] += 1
        if k == 49:
            extra.append([j, w, c, nonessential])
    assert len(rows) - len(extra) == len(old["other"]) + 1 + sum(
        v for _, v in old["optional"]
    )
    return {
        "promoted": hist,
        "restored": passed,
        "worker": log,
        "classes": [[*k, v] for k, v in sorted(signatures.items())],
        "fresh": extra,
    }


if __name__ == "__main__":
    emit(run)
