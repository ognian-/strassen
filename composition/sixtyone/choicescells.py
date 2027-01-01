"""Small-grid rotation controls, exposure submenus and compressed contact cells."""

from itertools import product

from ..fiftyeight.choicesoffset import compare, move
from ..fortyseven.common import past
from ..sixty.choicesbase import emit
from ..sixty.choicesdamage import run as excluded


def valid(x, t):
    y = []
    for i in range(0, len(x), 3):
        a, b, c = x[i : i + 3]
        k = a // t * t
        assert b - a <= t and c - b <= t
        assert 2 * (max(0, b - k - t) + max(0, c - k - t)) <= t + 2 * (a - k)
        assert a > k or 6 * (c - k - t) <= t + 2 * (b - k)
        if y:
            assert 0 <= a + b + c - y[-1] <= 7 * t
        y.append(a + b + c)
    return sum(int(v % t != 0) for v in x)


def close(q, t):
    K = [j + j // 3 for j in range(3 * q + 1)]
    states = [(0,) * (3 * q)]
    got = set(states)
    record = 0
    for x in states:
        for i in range(1, t + 1):
            y = move(x, i, K, t)
            z = tuple(a - y[0] // t * t for a in y)
            if z not in got:
                states.append(z)
                got.add(z)
                record = max(record, valid(z, t))
    assert record <= 3 * q - 2 * q // 3
    return [q, t, len(got), record]


def capacity(q):
    K = [0] * (3 * q + 1)
    for x in product(range(q + 1), repeat=4):
        k = sum(x) - min(x)
        K[k] = max(K[k], sum(x))
    assert K == [j + j // 3 for j in range(3 * q + 1)]
    return [q, K, compare(K, [2, 6, 9, 10, 7, 3, 7, 1], 12)]


def physical():
    outputs = []
    for i, keys, cells, _ in past(59, "retirement")["physical"]:
        caps = []
        for mask in range(1, 128):
            losses = [
                (len(C), max(t for j, t in enumerate(z) if mask >> j & 1))
                for C, z in cells
            ]
            K = [max(n for n, v in losses if v <= b) for b in range(4)]
            K = K[: K.index(3) + 1]
            caps.append([mask, K])
        outputs.append([i, keys, caps])
    assert [i for i in outputs] and len(outputs) == 4
    old = past(60, "choicesrot")["physical"][0]
    assert [[i, k, [c for c in caps if c[1][0] == 0]] for i, k, caps in outputs] == old
    return outputs


def run():
    old = excluded()
    import json

    assert json.loads(json.dumps(old)) == past(60, "choicesdamage")
    false = [[j, e, row] for j, e, q, low, high in old for row in low if row[2]]
    assert len(false) == 3
    return {
        "grids": [
            close(q, t) for q in (1, 2, 3) for t in range(1, {1: 14, 2: 9, 3: 6}[q])
        ],
        "capacities": [capacity(q) for q in range(1, 7)],
        "physical": physical(),
        "false": false,
    }


if __name__ == "__main__":
    emit(run)
