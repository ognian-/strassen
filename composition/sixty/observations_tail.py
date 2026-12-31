"""One entire ten-mark cylinder, plus independent row-XOR obstructions."""

from pathlib import Path
from subprocess import check_call, check_output
from tempfile import TemporaryDirectory

from ..fiftynine.ringshift import obstruction, rise, signed


def run():
    high = [3, 15, 11, 7, 3]
    menu = [[high[-i]] if i <= 5 else signed(i) for i in range(1, 11)]
    assert all(v in signed(5 - i) for i, v in enumerate(high))
    text = "".join(" ".join(map(str, [len(row), *row])) + "\n" for row in menu)
    with TemporaryDirectory() as d:
        src = Path(__file__).with_suffix(".cpp")
        out = Path(d) / "tail"
        check_call(["g++", "-O3", "-std=c++17", str(src), "-o", str(out)])
        records = [
            list(map(int, t.split()))
            for t in check_output([out], input=text, text=True).splitlines()
        ]
    stats = records[-5:]
    tails = records[:-5]
    assert stats[-2][-1] == len(tails)
    assert sum(y.bit_count() for *_, y in tails) == stats[-1][-1]
    controls = []
    for mode in range(3):
        for row in tails:
            w = row[:-2]
            sel = [(1 << 20) - 1 - row[-2], row[-2] ^ row[-1], row[-1]][mode]
            if not sel:
                continue
            i = next(rise(sel))
            a = menu[-1][i]
            assert not obstruction(w, 4)
            x = obstruction(w, 4, a // 2)
            y = obstruction([a, *w], 4)
            assert bool(x) == (mode == 0) and bool(y) == (mode < 2)
            controls.append([mode, a, w, x, y])
            break
    return {
        "upper": high,
        "extension": menu[-1],
        "totals": stats,
        "tails": tails,
        "sample": controls,
    }
