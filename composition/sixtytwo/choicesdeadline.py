"""A common route through the last affordable delay, and a tree checksum."""

from itertools import permutations

from ..sixtyone.choicescurrent import activate, cat, intervals
from ..sixtyone.choicesdispatch import Verify, loads, past, route
from ._write import emit


def dispatch():
    base = past(61, "choicesdispatch")
    S = Verify()
    W = base["base"]

    def word(h):
        e = 2 * ((h - 14) // 2)
        return W[:35] + [903] * e + W[35:]

    def score(w, h):
        p = loads(route(S, w, 1017), h)
        return [len(w), max(p), sum(p)]

    out = []
    for b in base["records"]:
        h = b["h"]
        if h < 15:
            continue
        w = word(h)
        m = next(i for i, (a, c) in enumerate(zip(w, word(h + 2))) if a != c)
        r = score(w, h)
        assert r == [b["length"], 26, b["price"]] and m == len(w) - 23
        early = [903] + w[:25] + w[26:] if h > 15 else None
        out.append(
            [h, m, r, score(early, h) if early else None, score(base["orders"][0], h)]
        )
    return out


def chord(d):
    places = list(intervals(d))
    seen = {}
    for w in permutations(range(d)):
        key = tuple(max(range(i, j + 1), key=w.__getitem__) for i, j in places)
        parity = sum(x > y for i, x in enumerate(w) for y in w[i + 1 :]) % 2
        seen.setdefault(key, {})[parity] = w
    assert len(seen) == cat(d)
    flags = {
        key: sum(k == i != j for k, (i, j) in zip(key, places)) % 2 for key in seen
    }
    rows = []
    for h, (i, j) in enumerate(places):
        if i == j:
            continue
        bad = []
        pairs = 0
        erased = {}
        for key, orders in seen.items():
            visible = key[:h] + key[h + 1 :]
            if visible in erased:
                old = erased[visible]
                pairs += 1
                assert flags[key] != flags[old]
                for bit in (0, 1):
                    if bit in orders and bit in seen[old]:
                        bad.append([orders[bit], seen[old][bit]])
                        break
            erased[visible] = key
        assert pairs == cat(j - i - 1) * cat(d - j + i - 1)
        rows.append([i, j, pairs, len(bad), bad[:1]])
    return [d, len(flags), sum(flags.values()), rows]


def run():
    data = [chord(i) for i in range(2, 8)]
    return {"chords": data, "supplier": activate(), "routes": dispatch()}


if __name__ == "__main__":
    emit(run)
