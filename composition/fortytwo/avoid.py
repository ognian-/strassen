from .common import get
from .compiler import c, TemporaryDirectory, Path, check_output


def run(times, inputs):
    _, _, plan = next(iter(c.schedules()))
    text = [len(plan["ops"]), len(plan["outputs"])]
    for op, a, b in plan["ops"]:
        text.extend((abs(a), abs(b)))
    text.extend(map(abs, plan["outputs"]))
    entries = []
    for (cap, extra, *_), best, mask, path in get("compiler", inputs)[0][1]:
        if extra != 5:
            continue
        starts = [mask]
        for j, h in path:
            starts.append(h & ~mask)
            mask = h
        ids = [t.bit_length() - 1 for t in starts if t]
        assert len(ids) == 17 - cap + 5
        for i in sorted(set(ids)):
            entries.append([cap, i, [j for j, t in enumerate(starts) if t >> i & 1]])
            text.extend([cap, i])
    with TemporaryDirectory() as d:
        exe = Path(d) / "avoid"
        check_output(
            [
                "g++",
                "-std=c++20",
                "-march=native",
                "-O3",
                Path(__file__).with_name("cut.cpp"),
                "-o",
                exe,
            ]
        )
        return [
            [*row, *map(int, line.split())]
            for row, line in zip(
                entries,
                check_output(
                    [exe, "--avoid"], text=True, input=" ".join(map(str, text))
                ).splitlines(),
                strict=True,
            )
        ]
