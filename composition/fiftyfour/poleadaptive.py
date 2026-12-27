"""Exact worst-case adaptive read prices and replayable six-bit question tables."""

from collections import Counter
from itertools import pairwise
from subprocess import check_output

from ..fortyseven.common import get
from ._principal import SENSORS, lists
from ._prioritysets import build
from .polecuts import labels


def policy(words, choices, expected=None):
    """Only sensor identities are needed on disk. Reconstruct the tree and every leaf."""
    used = Counter()
    records = []
    width = [0] * len(words)
    pos = 0

    def branch(fibre, prefix):
        nonlocal pos
        if len(fibre) == 1:
            records.append((prefix, fibre[0]))
            return
        s = choices[pos]
        x = words[s]
        # All previous reads agree. The extremes give the common length.
        a = min(x[i] for i in fibre)
        b = max(x[i] for i in fibre)
        p = 53 - (a ^ b).bit_length()
        assert width[s] < p <= 52
        if expected is not None:
            assert expected[pos] == 64 * s + p
        pos += 1
        used[s] += 1
        u = width[s]
        val = x[fibre[0]] >> (52 - u)
        assert val == a >> (52 - u) == b >> (52 - u)
        width[s] = p
        groups = [[], []]
        for i in fibre:
            groups[x[i] >> (52 - p) & 1].append(i)
        assert all(groups)
        for group in (
            sorted(groups, key=len, reverse=True)
            if len(groups[0]) != len(groups[1])
            else groups[::-1]
        ):
            tail = f"{x[group[0]]:052b}"[u:p]
            branch(group, prefix + tail)
        width[s] = u

    branch(list(range(len(words[0]))), "")
    assert len(choices) == pos == len(words[0]) - 1
    # Second pass from the supplied profiles. Match each emitted
    # string in a flat prefix index, with no free access to its address.
    table = dict(records)
    assert len(table) == len(records)
    assert all(not b.startswith(a) for a, b in pairwise(sorted(table)))
    cost = Counter()
    for a, i in records:
        code = ""
        for v in a:
            code += v
            if code in table:
                break
        assert code == a and table[code] == i
        cost[len(code)] += 1
    return cost, sorted(used.items()), table


def test(exe, row):
    n = row["n"]
    X = lists(n)
    words = [labels(X, j, k)[0] for j, k in SENSORS]
    text = (
        f"{len(X)} {len(words)}\n"
        + "\n".join(" ".join(map(str, row)) for row in words)
        + "\n"
    )
    results = check_output([exe], input=text, text=True).splitlines()
    checks = [list(map(int, t.split())) for t in results[:-1]]
    trace = list(map(int, results[-1].split()))
    choices = [i >> 6 for i in trace]
    cost, used, table = policy(words, choices, trace)
    B = max(cost)
    assert checks[-1][:2] == [B, 1] and all(not r[1] for r in checks[:-1])
    assert [r[0] for r in checks] == list(range((len(X) - 1).bit_length(), B + 1))
    # One physical layout. Store a sensor as six bits, independent of
    # the number of earlier buys. The set of candidate rows is public.
    marks = "".join(f"{z:06b}" for z in choices)
    duty = (-len(marks)) % 8
    stream = int(marks + "0" * duty, 2).to_bytes((len(marks) + 7) // 8)
    bits = "".join(f"{x:08b}" for x in stream)
    assert [int(bits[j : j + 6], 2) for j in range(0, len(marks), 6)] == choices
    F = row["best"]
    delta = F - B
    # A known n, panel and message count, public fixed winner. The
    # tree is byte aligned. Compare strict savings even at maximum depth.
    repay = (
        next(
            (
                k
                for k in range(
                    max(1, 8 * len(stream) // delta), 8 * len(stream) // delta + 10
                )
                if (k * F + 7) // 8 > len(stream) + (k * B + 7) // 8
            ),
            None,
        )
        if delta
        else None
    )
    return {
        "size": n,
        "checks": checks,
        "worst": B,
        "fixed": F,
        "cuts": sorted(cost.items()),
        "sensors": used,
        "body_bits": sum(d * w for d, w in cost.items()),
        "fixed_bits": len(X) * F,
        "one_copy": len(X) * F - sum(d * w for d, w in cost.items()) - 8 * len(stream),
        "first_net": repay,
        "samples": [(X[i], c) for c, i in table.items() if not i or i == len(X) - 1],
        "choices": stream.hex(),
    }


def run(times, inputs):
    data = get("polemenus", inputs)
    with build("poleadaptive") as exe:
        return {"trials": [test(exe, row) for row in data["results"]]}
