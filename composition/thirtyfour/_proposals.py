"""Pay up to six trials before an independently verified chart fallback."""

from collections import Counter
from time import perf_counter
from random import Random
from math import cos, pi
from .. import metasearch_pilot as m


def features(w):
    # First nonconstant path eigenvector at each symbol's current site,
    # and the first Walsh characters on the 15 comparison indicators.
    pos = [w.index(i) for i in range(6)]
    return (
        [round(10**6 * cos(pi * (i + 0.5) / 6)) for i in pos],
        [int(a < b) * 2 - 1 for i, a in enumerate(pos) for b in pos[:i]],
    )


def trial(data, i, bill):
    digits, start, states, ban, labels, n, idx = data
    u, x = start, states[start]
    bill["attempts"] += 1
    for d in m.WORDS[i]:
        t = digits[d]
        u |= t
        bill["checks"] += 1
        if u in ban:
            return -1
        x = m.join(x, states[t])
        bill["joins"] += 1
    bill["prices"] += 1
    bill["price_coordinates"] += sum(len(w) for p, w in labels)
    return len(
        {
            p + sum(bool(b) and not a & b for a, b in zip(x, w, strict=True))
            for p, w in labels
        }
    )


def proposals(banks, chart, times):
    out = []
    stamp = perf_counter()
    basis = {i: features(w) for i, w in m.WORDS.items()}
    times["basis"] = perf_counter() - stamp
    for arm, group in banks.items():
        for rule in [
            "identity",
            "normalized",
            "uniform",
            "neighbours",
            "descent",
            "suffix",
            "size",
            "frequency",
            "path",
            "walsh",
        ]:
            bill = Counter()
            failures = regret = 0
            elapsed = perf_counter()
            for case, (data, truth) in enumerate(group):
                digits, _, states, _, _, n, _ = data
                rng = Random(341 + case)
                observed = {}

                def probe(i):
                    if i not in observed:
                        observed[i] = trial(data, i, bill)
                    return observed[i] == n

                if rule in ("path", "walsh"):
                    seq = [9, 1, 720]
                    if not any(probe(i) for i in seq):
                        k = int(rule == "walsh")
                        mean = sum(observed.values())
                        a = [
                            sum(
                                (3 * y - mean) * basis[i][k][j]
                                for i, y in observed.items()
                            )
                            for j in range(len(basis[1][k]))
                        ]
                        bill["scores"] += 717

                        def estimate(i):
                            return -sum(x * y for x, y in zip(a, basis[i][k]))

                        seq = sorted(
                            (i for i in basis if i not in observed), key=estimate
                        )[:3]
                elif rule == "normalized":
                    bill["names"] += 6
                    slot = digits.index(m.MARK) if m.MARK in digits else 0
                    seq = [m.retag(i, slot) for i in [9, 1, 720, 7, 62, 10]]
                elif rule == "uniform":
                    seq = rng.sample(range(1, 721), 6)
                elif rule == "neighbours":
                    seq = [9] + rng.sample([i for i in basis if i != 9], 5)
                elif rule == "descent":
                    seq = [9]
                    while len(observed) < 6:
                        if probe(seq[-1]):
                            break
                        nbrs = (
                            m.swap(i, j)
                            for i in sorted(observed, key=lambda i: -observed[i])
                            for j in range(5)
                        )
                        seq.append(next(i for i in nbrs if i not in observed))
                    seq = []
                elif rule == "suffix":
                    seq = list(range(7, 13))
                elif rule in ("size", "frequency"):
                    bill["names"] += 6
                    if rule == "frequency":
                        bill["state_reads"] += sum(len(states[i]) for i in digits)
                        freq = Counter(
                            (k, v) for i in digits for k, v in enumerate(states[i])
                        )
                        vals = [
                            sum(freq[k, v] for k, v in enumerate(states[i]))
                            for i in digits
                        ]
                    else:
                        vals = [i.bit_count() for i in digits]
                    w = tuple(sorted(range(6), key=vals.__getitem__))
                    seq = [m.RANK[w[j:] + w[:j]] for j in range(6)]
                else:
                    seq = [9, 1, 720, 7, 62, 10]
                if n not in observed.values():
                    any(probe(i) for i in seq)
                assert len(observed) <= 6
                if n in observed.values():
                    assert m.win(truth, next(i for i, t in observed.items() if t == n))
                else:
                    failures += bool(truth)
                    regret += (n - max(0, max(observed.values()))) * bool(truth)
                    answer = chart(data, "chart", False, bill)
                    assert bool(truth) == bool(answer) and (
                        not answer or m.win(truth, answer)
                    )
            times[str(("paid", arm, rule))] = perf_counter() - elapsed
            out.append([arm, rule, failures, regret, bill])
    return out


def restore(banks, vertices):
    # A vertex may fail to separate, or even stop at a ban. Restore
    # a shared legal prefix, or replay the common blocked prefix.
    edges = [
        (i, j) for i in vertices for k in range(5) if (j := m.swap(i, k)) in vertices
    ]
    assert len(edges) == 36
    results = []
    for arm in ("native", "combined", "carriers"):
        calls = legal = successes = shared = blocked = 0
        for (digits, start, states, ban, labels, n, idx), truth in banks[arm]:
            if m.MARK not in digits:
                continue

            def descend(w, path):
                for i in w[len(path) - 1 :]:
                    u, x = path[-1]
                    t = digits[i]
                    if u | t in ban:
                        break
                    path.append((u | t, m.join(x, states[t])))
                return path

            slot = digits.index(m.MARK)
            words = {i: m.WORDS[m.retag(i, slot)] for i in vertices}
            rows = {i: descend(w, [(start, states[start])]) for i, w in words.items()}
            for i, j in edges:
                k = next(
                    x for x, (a, b) in enumerate(zip(words[i], words[j])) if a != b
                )
                calls += 1
                saved = rows[i][: k + 1]
                shared += len(saved) - 1
                blocked += len(saved) < k + 1
                assert descend(words[j], saved) == rows[j]
                legal += len(rows[j]) == 7
                successes += m.win(truth, m.retag(j, slot))
        results.append([arm, calls, legal, successes, shared, blocked])
    return results
