"""Ordered two-factor readings on two overlapping physical calendars."""

from itertools import combinations

from ..sixty.choicescompiler import addresses, past
from ._write import emit


def full(rows):
    # A probe returns a sign on both wires or a blank when one is lost.
    # Solve by remembering every pair of clients still indistinguishable.
    events = []
    for panel in rows:
        for i, (u, c) in enumerate(panel):
            for v, d in panel[:i]:
                if c != d:
                    events.extend((u, v, lost) for lost in range(4))
    probes = []
    for a, b in combinations(range(4), 2):
        for w in range(4):
            q = sum(
                1 << j
                for j, (u, v, lost) in enumerate(events)
                if lost not in (a, b)
                and ((2 * u[a] + u[b] == w) != (2 * v[a] + v[b] == w))
            )
            probes.append([a, b, w, q])
    goal = (1 << len(events)) - 1
    for n in range(1, 8):
        choices = []
        for S in combinations(range(len(probes)), n):
            m = 0
            for i in S:
                m |= probes[i][3]
            if m == goal:
                choices.append([probes[i][:3] for i in S])
        if choices:
            return [n, len(choices), choices[:8]]
    raise ValueError


def blur(rows):
    # Remove one report completely and forget the three remaining times.
    masks = []
    for m in range(16):
        ok = True
        for clients in rows:
            decoded = {}
            for x, c in clients:
                z = tuple(v ^ (m >> i & 1) for i, v in enumerate(x))
                for u in set(z):
                    ok &= decoded.setdefault(sum(z) - u, c) == c
        if ok:
            masks.append(m)
    return masks


def run():
    past_prices = past(61, "choicesquotes")["actions"]
    scripts = []
    for (span, old, V, q, t, panel, blurred), (span2, p, ops, _) in zip(
        addresses(), past_prices, strict=True
    ):
        assert span == span2 and [v for v, _ in panel] == p
        assert (q, t) == (56, 84)
        assert [V[q], V[q + 1], V[t], V[t + 1]] == [92, 97, 116, 121]
        rows = []
        for (u, v), rate in zip(ops, p, strict=True):
            a = u == 92
            b = v == 116
            rows.append(((a, a, b, b), rate - p[0]))
        assert not scripts or scripts == rows
        scripts = rows
    banks = past(60, "choicesstops")["calibrated"]
    loops = sorted({(tuple(v[1] for v in x), sign) for _, sign, _, x in banks})
    audit = [(x, (x[0], x[2])) for x, c in scripts]
    answers = []
    for marks in ([scripts], [loops], [scripts, loops], [audit], [audit, loops]):
        answers.append([full(marks), blur(marks)])
    print([(a[0:2], b) for a, b in answers], flush=True)
    return {"scripts": scripts, "loops": loops, "menus": answers}


if __name__ == "__main__":
    emit(run)
