"""Cyclic change of a marked shortcut word and its incoming residue."""

from collections import Counter
from itertools import product

from ..fiftytwo.histories import offset


def run(times, inputs):
    logs = []
    failures = {}
    for k in range(1, 17):
        groups = Counter()
        first = {}
        bad = set()
        for w in product((0, 1), repeat=k):
            s = sum(w)
            base = 3**s
            B = offset(w)
            D = offset(w[1:] + w[:1])
            assert 2 * D == 3 ** w[0] * B + w[0] * (2**k - base)
            for name, key, z in (
                ("bare", (s, B % base), D % base),
                ("first", (s, B % base, w[0]), D % base),
                ("back", (s, D % base, w[0]), B % base),
                ("extra", (s, D % (base * 3 ** w[0]), w[0]), B % base),
            ):
                tag = (name, key)
                fresh = tag not in first
                groups[name] += fresh
                _, old = first.setdefault(tag, (w, z))
                if old != z:
                    bad.add(tag)
                    failures.setdefault(name, [k, key, first[tag], (w, z)])
        count = Counter(name for name, key in bad)
        assert not count["first"] and not count["extra"]
        logs.append([k, groups, count])
    return {"records": logs, "first": failures}
