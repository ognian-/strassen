"""Return the price of an honest full integer decoder to the two emergency dates."""

import argparse
import json
from functools import cache
from itertools import combinations
from pathlib import Path

from composition.sixty.rewriting import DIR, opt, winners

from .issued_stock import blocks, subsets


def profile(masks, images):
    peaks = {
        int(m): {int(i): max(t[0] for t in threats) for i, threats in panel.items()}
        for m, panel in images.items()
    }
    daily, [(f, g)] = winners(masks, 2)
    allmenus = [m for m, x in enumerate(masks[:63]) if x]
    tags = opt(masks, (f, g))
    floor = max(peaks[63].values())
    assert all(peaks[63][i] <= x for row in peaks.values() for i, x in row.items())
    early = max(
        peaks[m][i]
        for m, s in zip((f, g), tags, strict=True)
        for i in range(72)
        if s >> i & 1
    )

    def test(cap):
        live = [
            sum(1 << i for i, v in peaks.get(m, {}).items() if v <= cap)
            for m in range(64)
        ]
        books = [blocks(live, m, tag) for m, tag in zip((f, g), tags, strict=True)]
        assert all(a[(63,)][1] == m for a, m in zip(books, (f, g), strict=True))

        @cache
        def bill(bit, T):
            h = 0
            for i in range(72):
                if tags[bit] >> i & 1:
                    h = max(
                        h,
                        min(
                            (m.bit_count(), peaks[m][i]) for m in T if live[m] >> i & 1
                        )[1],
                    )
            return h

        best = {}
        for extra in combinations(allmenus, 3):
            sets = subsets((*extra, 63))
            left = [a for a in sets if a in books[0]]
            right = [b for b in sets if b in books[1]]
            for a in left:
                c, u = books[0][a]
                for b in right:
                    e, v = books[1][b]
                    key = u.bit_count(), v.bit_count()
                    if key not in best or c + e <= best[key][0]:
                        row = (c + e, max(bill(0, a), bill(1, b)), a, b)
                        if key not in best or row < best[key]:
                            best[key] = row

        out = {}
        for r in range(7):
            s = min(r, 5)
            val = min(a for (x, y), a in best.items() if x >= r and y >= s)
            row = {"editable": val}
            for n in (2, 4):
                branches = [
                    min(
                        (c, bill(i, A), A)
                        for A, (c, m) in books[i].items()
                        if m.bit_count() >= k and len(A) <= n
                    )
                    for i, k in enumerate((r, s))
                ]
                row[f"per_flag_{n}"] = [
                    sum(c for c, h, b in branches),
                    max(h for c, h, b in branches),
                    *(b for c, h, b in branches),
                ]
            out[r] = row
        return out

    free = test(max(max(x.values()) for x in peaks.values()))
    return {
        "first": daily,
        "earliest_height": early,
        "absolute_height": floor,
        "no_cap": free,
        "cap_first": test(early),
        "cap_absolute": test(floor),
    }


def run():
    data = json.loads((DIR / "upgrade.json").read_text())
    prices = json.loads((DIR.parent / "campaign61/issued_peak.json").read_text())[
        "by_address"
    ]
    stock = json.loads((DIR.parent / "campaign61/issued_stock.json").read_text())
    out = {}
    for name, p in data.items():
        tab = profile(p["reserve"]["served_masks"], prices[name])
        for r, row in tab["no_cap"].items():
            old = stock[name]["boundaries"][f"{r},{min(r, 5)}"]
            assert row["editable"][0] == old["editable"][0]
            assert all(
                row[f"per_flag_{k}"][0] == old["remembered"][str(k)][0] for k in (2, 4)
            )
        out[name] = tab
    return out


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("--out", type=Path, required=True)
    cli.parse_args().out.write_text(json.dumps(run(), separators=(",", ":")) + "\n")
