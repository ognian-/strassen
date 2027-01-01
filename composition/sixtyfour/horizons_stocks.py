"""Refute purchase budgets using literal binary words on the original signed boards."""

from itertools import combinations

import numpy as np

from ..sixtyone import horizons_stocks as S
from ._write import emit


def trial(h, ledger, old):
    U, I = S.receiver(h)
    n = len(I)
    active = I + ledger["entrants"] + ledger["chosen"]
    J = sorted(set(range(len(U))) - set(active))
    H = S.relations(U[active + J].astype(np.int16), n, 2)
    assert np.array_equal(H[:, n:], np.eye(H.shape[0]))
    sig = []
    for j in range(len(active)):
        sig.append(
            int.from_bytes(np.packbits(H[:, j] % 2, bitorder="little"), "little")
        )
    s = len(active) - n
    lo = [x & ((1 << s) - 1) for x in sig]
    short = []
    for hit in old["ties"]:
        z = 0
        for i in hit:
            z ^= sig[i]
        assert z & ((1 << s) - 1) == 0
        short.append(z >> s)
    words = {}

    def emit(w):
        z = 0
        for i in w:
            z ^= sig[i]
        assert not z & ((1 << s) - 1)
        words.setdefault(z >> s, sorted(w))

    # Every disjoint triple/pair collision gives an actual word.
    # Rotate the order to avoid a dependence on the first input coordinates.
    ix = np.random.default_rng(42).permutation(len(active))
    i, j = np.triu_indices(len(ix), 1)
    x, y = ix[i], ix[j]
    keys = np.array(lo, np.uint64)
    both = keys[x] ^ keys[y]
    # Retain one pair per exact hash bucket. Collisions can only
    # shrink this sufficient obstruction.
    bits = min(s, 22)
    m = (1 << bits) - 1
    pos = np.full(1 << bits, -1, np.int32)
    pos[both & m] = np.arange(len(x), dtype=np.int32)
    for j in ix[:100]:
        goal = both ^ keys[j]
        ix0 = pos[goal & m]
        for k in np.flatnonzero(both[ix0] == goal):
            h0 = ix0[k]
            if h0 < 0:
                continue
            w = list(map(int, (x[k], y[k], j, x[h0], y[h0])))
            if len(set(w)) == 5:
                emit(w)
        if len(words) >= 400:
            break
    print(h, len(words), flush=True)
    words.pop(0, None)
    requirements = sorted(words, key=lambda x: (x.bit_count(), x))
    # Count the size-k trial by splitting at k-2. A bit represents
    # one unordered pair in the upper tail of the installation.
    pairs = list(combinations(range(len(J)), 2))
    t, v = np.array(pairs).T

    def bits(a):
        return int.from_bytes(np.packbits(a, bitorder="little"), "little")

    def pair(z):
        f = np.unpackbits(
            np.frombuffer(z.to_bytes((len(J) + 7) // 8, "little"), np.uint8),
            bitorder="little",
        )
        return bits(f[t] | f[v]), bits(f[t] & f[v])

    full = [(w, *pair(w)) for w in sorted(short, key=int.bit_count)]
    first = [(w, pair(w)[0]) for w in requirements]
    starts = [bits(t > j) for j in range(-1, len(J))]

    def cover(k):
        visited = 0
        for prefix in combinations(range(len(J)), k - 2):
            visited += 1
            keep = starts[1 + max(prefix, default=-1)]
            z = sum(1 << i for i in prefix)
            for w, s1, s2 in full:
                degree = (w & z).bit_count()
                if not degree:
                    keep &= s2
                elif degree == 1:
                    keep &= s1
                if not keep:
                    break
            if not keep:
                continue
            for w, s1 in first:
                if not w & z:
                    keep &= s1
                if not keep:
                    break
            if keep:
                ans = [J[i] for i in (*prefix, *pairs[(keep & -keep).bit_length() - 1])]
                return [k, ans, visited]
        return [k, None, visited]

    L = []
    for k in range(2, 5):
        e = cover(k)
        L.append(e)
        if e[1]:
            break
    return {
        "size": n,
        "old": len(active),
        "spares": J,
        "double": short,
        "single": [[t, words[t]] for t in requirements],
        "trials": L,
    }


def run():
    data = S.old(60, "horizons")["integral"]["stocks"]
    older = S.old(62, "horizons_stocks")["stocks"]
    return [trial(h, d, s) for h, (d, s) in enumerate(zip(data, older, strict=True), 6)]


if __name__ == "__main__":
    emit(run)
