"""One-time primitive timing calibration, pinned before testing new orders."""

from statistics import median
from time import perf_counter_ns

WIDTHS = (8, 64, 256, 1024, 4096, 16384)


def measure(op, x, y):
    # Exclude setup. Simulate the access to cached operands and storage
    # of one result. These are isolated samples, not end-to-end predictions.
    env = {"x": x}
    data = {1: x, 2: y}

    def read(i):
        return data[i]

    def gate():
        if op == "load":
            data[3] = env["x"]
        elif op == "test":
            return bool(data[1])
        else:
            a, b = read(1), read(2)
            data[3] = a + b if op == "+" else a - b if op == "-" else a * b

    samples = []
    n = 64 if op == "*" and x.bit_length() * y.bit_length() >= 4096**2 else 512
    for _ in range(9):
        start = perf_counter_ns()
        for i in range(n):
            gate()
        samples.append((perf_counter_ns() - start) // n)
    return int(median(samples))


def run():
    data = {}
    for op in ("load", "test", "+", "-", "*"):
        for i, x in enumerate(WIDTHS):
            for j, y in enumerate(WIDTHS[: i + 1]):
                if op in ("load", "test") and (i or j):
                    continue
                data[op, i, j] = measure(op, (1 << x) - 3, (1 << y) - 5)
    return dict(widths=WIDTHS, ns=[(*k, v) for k, v in data.items()])
