"""Shortest reversal of fully framed square and line prices on equal pair counts."""

from collections import defaultdict
from itertools import pairwise, product

from ._motion import VALUES, WIDTHS, table
from ._motioncodec import library
from ._prioritysets import build
from .motionfiles import checked, choose


def fibres(n):
    rows = defaultdict(list)
    for x in product(VALUES, repeat=n):
        rows[x[0], x[-1], tuple(sorted(pairwise(x)))].append(bytes(x))
    return list(rows.values())


def price(lib, seq, model):
    t = table(model)
    matrix, (size, bits, w, p, choices) = choose(lib, seq, t, 0)
    msg, _, _ = checked(seq, t, WIDTHS[w], 0, p, choices, (size, bits))
    return [size, bits, msg.hex(), list(choices), matrix]


def run(times, inputs):
    result = []
    with build("motion", ("-fPIC", "-shared")) as path:
        lib = library(path)
        for n in range(1, 6):
            groups = fibres(n)
            reversals = []
            count = total = 0
            for seqs in groups:
                if len(seqs) < 2:
                    continue
                count += 1
                total += len(seqs)
                row = [
                    [list(s), price(lib, s, "square"), price(lib, s, "line")]
                    for s in seqs
                ]
                gaps = [a[0] - b[0] for _, a, b in row]
                if min(gaps) < 0 < max(gaps):
                    reversals.append(row)
            result.append([n, len(groups), count, total, reversals])
    return {
        "columns": "length fibres nonsingletons words_in_nonsingletons strict_reversal_fibres",
        "members": "input_bytes square line",
        "method": "bytes unpadded_body_bits message_hex actions byte_cost_matrix(width 1 2 4 mixed, each carry reset)",
        "rows": result,
    }
