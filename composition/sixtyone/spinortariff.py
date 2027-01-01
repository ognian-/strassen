"""Exact physical single-plane prices on the 162 quartic signed classes."""

from collections import Counter
from itertools import product

import numpy as np

from ..sixty.choicesbase import emit
from .spinorcharts import inter


def letters(k):
    return [(k >> (2 * i)) & 3 for i in range(4)]


def phase(u, r):
    return -1 if (u & r).bit_count() % 2 else 1


def check_cost(x):
    assert len(set(x)) == len(x)
    w = Counter()
    for z in range(256):
        ones = sum((v & z).bit_count() % 2 for v in x)
        w[ones] += 1
        w[len(x) - ones] += 1
    assert w[0] == 1
    return sorted(w.items())


def receiver(words, omit=None):
    def tree(pop, d):
        if len(pop) == 1:
            return pop[0]
        if len(pop) > 2**d:
            return None
        queue = []
        for j in range(1, 256):
            if j == omit:
                continue
            v = [u for u in pop if phase(u, j) < 0]
            m = max(len(v), len(pop) - len(v))
            if m <= 2 ** (d - 1):
                queue.append((m, j, v))
        for _, j, v in sorted(queue):
            negative = tree(v, d - 1)
            if negative is None:
                continue
            positive = tree([u for u in pop if phase(u, j) > 0], d - 1)
            if positive is not None:
                return [j, positive, negative]
        return None

    t = tree(words, 7)
    assert t is not None
    return t


def direct(words):
    # Every test uses one actual plane. Sum its sixteen intersections with
    # the constituent planes in Z+, then subtract the hyperplane term.
    list_of_slopes = np.array([letters(i) for i in range(256)])
    z = [(words[i], s) for i in range(81) for s in (1, -1)]
    points = np.array([[phase(u, j) * s for j in range(256)] for u, s in z])
    for i, (u, s) in enumerate(z):
        edge = [
            [k for k in range(4) if phase(k, v) == (s if t == 0 else 1)]
            for t, v in enumerate(letters(u))
        ]
        A = np.array(list(product(*edge)))
        r = (A[:, None, :] == list_of_slopes).sum(axis=2)
        signed = 2 * np.array([inter(k, 4) for k in range(5)])[r].sum(axis=0) - 8
        assert np.array_equal(signed, -8 * points[i])
    return z, points


def adaptive(states, points, normal, backup):
    costs = Counter()
    for i, (u, s) in enumerate(states):
        for loss in range(9):  # eight possible arrivals or no loss
            used = set()

            def ask(j, loss=loss, used=used, i=i):
                assert j not in used
                used.add(j)
                return None if len(used) - 1 == loss else int(points[i, j])

            base = 0
            value = ask(base)
            if value is None:
                base = 1
                value = ask(base)
                t = backup[0]
            else:
                t = normal
            first = None
            while type(t) is list:
                q, p, n = t
                answer = ask(q ^ base)
                if answer is None and first is None:
                    t = backup[1]
                    continue
                if answer is None:
                    j, r = first
                    answer = ask(q ^ j) * r * value
                if first is None:
                    first = q, answer
                t = p if answer == value else n
            assert t == u and value * phase(base, t) == s
            costs[len(used)] += 1
    return sorted(costs.items())


def run():
    words = [u for u in range(256) if all(letters(u))]
    states, points = direct(words)
    assert {u ^ v for u in words for v in words} == set(range(256))
    t = receiver(words)
    backup = [receiver(words, j) for j in (1, t[0])]
    fixed = [
        [0, 1, 2, 4, 8, 16, 32, 64, 128],
        [0, 1, 2, 4, 8, 16, 32, 64, 128, 255],
        [0, 249, 217, 21, 48, 198, 243, 99, 226, 235, 60, 135, 122, 199],
        [47, 198, 89, 254, 243, 180, 1, 2, 4, 8, 16, 32, 64, 128, 0],
    ]
    checks = []
    for i, x in enumerate(fixed):
        w = check_cost(x)
        assert w[1][0] == i + 1
        checks.append([x, w])
    return {
        "fixed": checks,
        "tree": t,
        "reserves": backup,
        "decisions": adaptive(states, points, t, backup),
    }


if __name__ == "__main__":
    emit(run)
