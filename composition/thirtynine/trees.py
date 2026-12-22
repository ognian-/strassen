"""Constrained joins over intervals of ordered child clades."""

from ..thirtythree.stems import named
from collections import Counter


def panel(children, fixed, states, f, cut, ban, must, keys):
    out = []
    for seq in [
        sorted(children),
        sorted(children, key=lambda x: (x.bit_count(), x)),
        sorted(children, key=lambda x: states[x]),
    ]:
        D = {}
        clipped = 0
        count = 0
        for n in range(1, len(seq) + 1):
            for i in range(len(seq) + 1 - n):
                j = i + n
                L = D[i, j] = {}
                if n == 1:
                    L[states[seq[i]]] = ()
                    continue
                q = sum(seq[i:j])
                if q in ban:
                    continue
                for m in range(i + 1, j):
                    for a, t in D[i, m].items():
                        for b, u in D[m, j].items():
                            count += 1
                            v = f.join(a, b)[0]
                            L.setdefault(v, (*t, *u, q))
                if len(L) > 128 and n < len(seq):
                    clipped += len(L) - 128
                    D[i, j] = dict(sorted(L.items())[:128])
        wins = Counter()
        examples = {}
        for v, tree in D[0, len(seq)].items():
            assert must <= fixed | set(tree) and len(fixed | set(tree)) == 94
            bills = [
                p + f.empty(v & x).bit_count() - f.empty(x).bit_count()
                for p, x in map(keys.get, range(1, 19))
            ]
            answer = tuple(i for i, t in enumerate(bills, 1) if t == min(bills))
            wins[answer] += 1
            examples.setdefault(answer, [bills, tree])
        out.append(
            [
                seq,
                count,
                clipped,
                [[w, n, examples[w]] for w, n in sorted(wins.items())],
            ]
        )
    return out


def run(times, inputs):
    return named(panel)
