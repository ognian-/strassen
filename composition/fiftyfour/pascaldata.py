"""Freeze the twelve ordered, raw Pascal slope streams in little-endian pairs."""

from struct import iter_unpack, pack

from ..fiftythree._streams import source
from .common import old


def unpack(G):
    for n, m, N, Z, F in G:
        active = bytes.fromhex(F)
        assert len(active) == (N + 7) // 8 and 4 * N == len(bytes.fromhex(Z))
        yield (
            n,
            m,
            [
                (a, b, (active[i // 8] >> (i % 8)) & 1)
                for i, (a, b) in enumerate(iter_unpack("<hh", bytes.fromhex(Z)))
            ],
        )


def run(times, inputs):
    S = source(times, inputs)
    out = []
    for (n, m), L in S.items():
        flags = bytearray((len(L) + 7) // 8)
        words = bytearray()
        for i, (a, b, c) in enumerate(L):
            assert -512 < a < 512 and -2048 <= b < 2048
            flags[i // 8] |= int(c) << (i % 8)
            words += pack("<hh", a, b)
        out.append([n, m, len(L), words.hex(), flags.hex()])
    assert {(n, m): L for n, m, L in unpack(out)} == S
    assert [q[:3] for q in out] == [
        t[:3] for t in old("streams")["records"] if t[3] == 5
    ]
    return out
