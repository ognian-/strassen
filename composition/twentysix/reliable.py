"""Post hoc. Least crossing cost at distance three for five knot probes."""

from functools import cache
from itertools import combinations
from .common import get
from .knots import classify, decode, histories, matrix, observe, proof, suff


def correct(readings, probes):
    """Recover the one valid pure action at distance at most one."""
    out = set()
    # Corrupted triples need not have an inverse. Try every triple for a
    # determinant-one solution, then check against the entire received word.
    for t in combinations(range(5), 3):
        data = tuple(readings[i] for i in t)
        if any(x < 1 or x % 2 == 0 for x in data):
            continue
        m = decode(data, tuple(probes[i] for i in t), allow_invalid=True)
        if (
            m is not None
            and sum(x != y for x, y in zip(observe(m, probes), readings)) <= 1
        ):
            out.add(m)
    if len(out) != 1:
        raise ValueError("no unique correction")
    return out.pop()


def run(times, inputs):
    panel = get("knots", inputs)["panel"]
    assert not panel["extension"]["remaining"]
    words, ks = zip(*suff(6))
    assert list(words[:52]) == panel["probes"]
    sample = list(histories(4))
    table = list(zip(*(observe(m, ks) for _, m in sample)))

    @cache
    def collision(t):
        seen = {}
        for i, v in enumerate(zip(*(table[j] for j in t))):
            if v in seen:
                return [t, sample[seen[v]][0], sample[i][0], v]
            seen[v] = i

    # A quintuple through four would need every four-subset on the proved
    # list. By the XXVI four-probe exhaustion, every other one has a collision.
    @cache
    def proved(t):
        return bool(proof([ks[i] for i in t]))

    four = {
        t
        for t in combinations(range(52), 4)
        if all(proved(r) for r in combinations(t, 3))
    }
    assert len(four) == 164
    for t in four:
        for i in range(t[-1] + 1, 52):
            assert not all((*q, i) in four for q in combinations(t, 3))

    cheap = [
        collision(t)
        for t in combinations(range(52), 3)
        if sum(len(words[i]) for i in t) <= 8
    ]
    assert len(cheap) == 1288 and all(cheap)
    bad = {}
    open_sets = []
    for group in panel["optimal"]:
        for i in range(52, len(ks)):
            for a, b in combinations(group, 2):
                t = a, b, i
                if collision(t):
                    bad[t] = collision(t)
                    break
            else:
                open_sets.append((*group, i))
    extension = classify(words, ks, open_sets)
    assert not extension["remaining"]

    # A single explicit upper panel suffices. Readings may be corrupted
    # anywhere, including by odd values themselves valid on other braids.
    winner = ("aaab", "abAA", "Abbb", "ABaa", "AAbbAb")
    probes = tuple(map(matrix, winner))
    assert all(
        m in ks and len(words[ks.index(m)]) == len(w) for w, m in zip(winner, probes)
    )
    triples = [[t, proof([probes[i] for i in t])] for t in combinations(range(5), 3)]
    assert all(v for t, v in triples)
    tested = 0
    for _, m in sample:
        readings = observe(m, probes)
        assert correct(readings, probes) == m
        for i in range(5):
            for wrong in (0, readings[i] + 2, readings[i] + 4, readings[i] + 64):
                x = list(readings)
                x[i] = wrong
                assert correct(x, probes) == m
                tested += 1
    return dict(
        winner=winner,
        proofs=triples,
        tested=tested,
        through_four=sorted(four),
        suffixes=words[52:],
        cheap=cheap,
        initial=list(bad.values()),
        extension=extension,
    )
