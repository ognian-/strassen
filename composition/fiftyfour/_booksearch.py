"""Minimum emitted lengths, writers and lazy recovery of all ties."""

from contextlib import contextmanager
from ctypes import CDLL, c_char_p, c_int, c_int64, c_void_p
from dataclasses import dataclass
from functools import cache

import numpy as np

from ._bookcodec import (
    MIXED,
    STRIDES,
    WIDTH,
    aligned,
    bits,
    canonical,
    codes,
    correction,
    descriptor,
    values,
)
from ._prioritysets import build


@contextmanager
def accelerator():
    with build("_bookcost", flags=("-fPIC", "-shared")) as path:
        lib = CDLL(str(path))
        p = c_void_p
        lib.price.argtypes = [c_char_p, c_int, c_int, p, c_int, c_int, p, p, p]
        lib.plan.argtypes = [c_int, p, p, p]
        lib.cold_reads.argtypes = [
            c_char_p,
            c_int,
            c_int,
            p,
            c_int,
            p,
            c_int,
            c_int,
            p,
            p,
            c_int,
            p,
            p,
            p,
        ]
        lib.cold_reads.restype = c_int64
        lib.price.restype = lib.plan.restype = None
        yield lib


@cache
def rows(row, learned):
    return np.array(
        sorted(
            (v, len(w[0]), i)
            for i, (v, w) in enumerate(
                zip(values(row, learned), codes(row), strict=True)
            )
        ),
        dtype=np.int32,
    )


@dataclass
class Search:
    row: int
    e: int
    model: object
    choices: np.ndarray
    paths: np.ndarray
    sizes: np.ndarray

    def setup(self):
        return descriptor(self.model, self.e)

    def totals(self, s, w, shared=False):
        n = len(self.choices)
        step = STRIDES[s] or max(1, n)
        header = 6 + 4 * max(0, (n - 1) // step)
        model = 0 if shared else len(self.setup())
        size, cost = map(int, self.sizes[s, w])
        return (
            header + (model + 7) // 8 + size,
            8 * header + model + cost,
            12 * s + 4 * self.e + w,
            self.row,
        )

    def memory(self):
        return self.choices.nbytes + self.paths.nbytes + self.sizes.nbytes


def optimize(lib, src, row, e, model):
    n = len(src)
    if n >= 1 << 25:
        raise ValueError("use a shorter trial for 32-bit suffix costs")
    if e not in range(3) or any(not -32768 <= d < 32768 for d in model.named):
        raise ValueError("bad correction model")
    canonical(model.named, model.depths)
    arr = rows(row, model.learned)
    names = np.array(model.named, dtype=np.int32)
    depths = np.array(model.depths, dtype=np.int32)
    choices = np.zeros((n, 3, 4), dtype=np.int16)
    paths = np.zeros((3, n, 2), dtype=np.int32)
    sizes = np.zeros((3, 4, 2), dtype=np.int64)
    lib.price(
        src,
        n,
        len(arr),
        arr.ctypes.data,
        e,
        len(names),
        names.ctypes.data,
        depths.ctypes.data,
        choices.ctypes.data,
    )
    lib.plan(n, choices.ctypes.data, paths.ctypes.data, sizes.ctypes.data)
    return Search(row, e, model, choices, paths, sizes)


def select(searches, s, shared=False):
    totals = [q.totals(s, w, shared) for q in searches for w in range(4)]
    best = min(totals)
    mask = sum(1 << j for j, t in enumerate(totals) if t[0] == best[0])
    return best, mask, totals


FIELDS = (
    "header",
    "subtable",
    "law",
    "setup_padding",
    "directory",
    "width",
    "tag",
    "literal",
    "k",
    "observation",
    "rank_or_labels",
    "correction",
    "tail",
    "padding",
)


def write(src, q, s, w):
    """Emit the canonical path of one cold mode and audit actual field widths."""
    n = len(src)
    mode = 12 * s + 4 * q.e + w
    step = STRIDES[s] or max(1, n)
    setup = q.setup()
    header = n.to_bytes(4) + bytes((q.row, mode)) + aligned(setup)
    data = bytearray()
    directory = bytearray()
    addresses = codes(q.row)
    V = values(q.row, q.model.learned)
    table = canonical(q.model.named, q.model.depths)
    # Views avoid a forest of Python backpointer objects.
    opts = memoryview(q.choices)
    paths = memoryview(q.paths)
    width = tag = literal = k = obs = address = error = tail = pad = 0
    for start in range(0, n, step):
        if start:
            directory.extend(len(data).to_bytes(4))
        end = min(start + step, n)
        parts = []
        i = start
        while i < end:
            j = paths[s, i, 1] if w == 3 else w
            length = WIDTH[j]
            if i + length > end:
                assert w != 3
                tail += 8 * (end - i)
                parts.append(bits(int.from_bytes(src[i:end]), 8 * (end - i)))
                break
            if w == 3:
                parts.append(MIXED[j])
                width += len(MIXED[j])
            tag += 1
            slot = opts[i, j, 0]
            x = int.from_bytes(src[i : i + length])
            if slot < 0:
                literal += length * 8
                parts.append(bits(x, 8 * length + 1))
            else:
                word, a, b = addresses[slot]
                delta = correction(q.e, table, x - V[slot])
                parts.append("1" + word + delta)
                k += a
                obs += b
                address += len(word) - a - b
                error += len(delta)
            i += length
        u = "".join(parts)
        pad += (-len(u)) % 8
        data.extend(aligned(u))
    blob = header + bytes(directory) + bytes(data)
    subtable = 13 * len(q.model.learned)
    bill = [
        48,
        subtable,
        len(setup) - subtable,
        (-len(setup)) % 8,
        len(directory) * 8,
        width,
        tag,
        literal,
        k,
        obs,
        address,
        error,
        tail,
        pad,
    ]
    size, cost, _, _ = q.totals(s, w)
    assert sum(bill) == len(blob) * 8 == size * 8 and cost == sum(bill) - bill[3] - pad
    return blob, bill


def ties(src, q, s, w, chunk=0, rounded=True):
    """Generate every optimal chunk bit path, before padding. Cartesian
    products give every file tie for this mode, without recursion limits.
    Uses the public book directly as an independent record enumerator.
    """
    step = STRIDES[s] or max(len(src), 1)
    start = chunk * step
    end = min(start + step, len(src))
    if chunk < 0 or (start >= end and (chunk or src)):
        raise IndexError(chunk)
    V = values(q.row, q.model.learned)
    addresses = codes(q.row)
    table = canonical(q.model.named, q.model.depths)
    suffix = {end: 0}
    if w == 3:
        suffix.update((i, int(q.paths[s, i, 0])) for i in range(start, end))
    else:
        z = WIDTH[w]
        cut = end - (end - start) % z
        suffix[cut] = (end - cut) * 8
        for i in range(cut - z, start - 1, -z):
            suffix[i] = suffix[i + z] + int(q.choices[i, w, 1])
    limit = suffix[start]
    if rounded:
        limit += (-limit) % 8

    def edges(i, budget):
        for j in (2, 1, 0) if w == 3 else (w,):
            z = WIDTH[j]
            if i + z > end:
                if w != 3:
                    yield end, bits(int.from_bytes(src[i:end]), 8 * (end - i))
                continue
            prefix = MIXED[j] if w == 3 else ""
            room = budget - len(prefix) - suffix[i + z] - 1
            if room < int(q.choices[i, j, 1]) - 1:
                continue
            x = int.from_bytes(src[i : i + z])
            if 8 * z <= room:
                yield i + z, prefix + "0" + bits(x, 8 * z)
            for slot, v in enumerate(V):
                word = addresses[slot][0]
                if len(word) >= room:
                    continue
                delta = correction(q.e, table, x - v)
                if len(word) + len(delta) <= room:
                    yield i + z, prefix + "1" + word + delta

    if start == end:
        yield ""
        return
    stack = [(edges(start, limit), limit)]
    parts = []
    while stack:
        choices, budget = stack[-1]
        entry = next(choices, None)
        if entry is None:
            stack.pop()
            if parts:
                parts.pop()
            continue
        i, word = entry
        if i == end:
            yield "".join(parts) + word
        else:
            parts.append(word)
            left = budget - len(word)
            stack.append((edges(i, left), left))


def prefix_rows(entries):
    return np.array([(int(s or "0", 2), len(s)) for s in entries], dtype=np.uint32)


@cache
def installed(row):
    return prefix_rows(s for s, *_ in codes(row))


def random_reads(lib, blob, reader, positions):
    # Reconstitute the fitted trie from the header, never from training.
    if reader.body.obj is not blob or len(blob) >= 1 << 27 or reader.n >= 1 << 25:
        raise ValueError("expected the matching trial reader")
    if any(not 0 <= i < reader.n for i in positions):
        raise IndexError("request outside file")
    offsets = np.ascontiguousarray(positions, dtype=np.int32)
    if offsets.ndim != 1:
        raise ValueError("expected a list of positions")
    cuts = np.asarray(reader.cuts, dtype=np.int32)
    words = installed(blob[4])
    vals = np.asarray(reader.V, dtype=np.int32)
    table = {d: s for s, d in reader.errors[0].items()} if reader.e == 2 else {None: ""}
    esc = table.pop(None)
    errors = prefix_rows([*table.values(), esc])
    names = np.array(list(table), dtype=np.int32)
    out = np.empty(len(positions), dtype=np.uint8)
    total = lib.cold_reads(
        bytes(reader.body),
        reader.n,
        reader.block,
        offsets.ctypes.data,
        len(positions),
        cuts.ctypes.data,
        blob[5],
        len(vals),
        words.ctypes.data,
        vals.ctypes.data,
        len(names),
        errors.ctypes.data,
        names.ctypes.data,
        out.ctypes.data,
    )
    expected = sum(
        min(reader.n - i // reader.block * reader.block, reader.block)
        for i in positions
    )
    if total != expected:
        raise AssertionError((total, expected))
    return total, out.tobytes()
