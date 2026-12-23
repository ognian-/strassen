"""When can the consecutive three-write reservation actually be completed?"""

from ..fortyfive.versions import old, one_case
from .common import old as prior


def possible(keys, date, cap):
    # Every acquired catalogue has at least three fragments. No earlier
    # write is needed. Either service order fits once both keys recur.
    j = date - 1
    return (
        cap >= 3
        and j + 1 < len(keys)
        and all(keys[t] in keys[t + 1 :] for t in (j, j + 1))
    )


def run(times, inputs):
    log = []
    for i, q in enumerate(old("comparisons")["runs"]):
        script = q["script"]
        indexes = [0, 1, 2, 3, 4, 7, 5, 6]
        changes = [script[k] for k in indexes]
        ref = q["rows"][8:16]
        seen = {}
        control = []
        for k in indexes:
            row = ref[k][:]
            label = k if row[3] < 0 else row[3]
            row[3] = seen.get(label, -1)
            seen.setdefault(label, len(control))
            control.append(row)
        keys = [j if t[3] < 0 else t[3] for j, t in enumerate(control)]
        values = one_case((i, 1, 3, changes, control, 3))[-1]
        dates = prior("versions")[0][2]
        first = dates[int(sum(x >= 48 for x, y in changes[0]) <= 2)]
        for cap in (3, 4):
            good = [d for d in range(1, 9) if possible(keys, d, cap)]
            for rows in values:
                assert good == sorted({d for w, b, d, m in rows if w <= cap and d > 0})
            prefix = next(
                (k for k in range(first + 1, 9) if possible(keys[:k], first, cap)), None
            )
            log.append([i, cap, keys, first, good, prefix])
    return log
