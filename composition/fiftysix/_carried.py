"""Read and validate the charge and first-service trace after every substitution."""

from ..fiftyfour._dates import read


def replay(B, path, carry):
    Q = B.P[:]
    prev = False
    record = []
    for h, v in path:
        assert Q[h] != v
        Q[h] = v
        bill, free, date = read(Q, B.H, B.initial)
        assert not carry or free or not prev
        prev = free
        record.append([h, v, bill, free, date])
    return max(a[2] for a in record), record
