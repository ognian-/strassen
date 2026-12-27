"""Whole-file standard formats with a shared external restart directory."""

import bz2
import ctypes
import gzip
import lzma
import sys
import zlib
from struct import Struct

CODECS = {0: "Raw", 128: "Gzip", 129: "Bzip2", 130: "XZ", 131: "Zstd"}
STRIDES = (0, 64, 256)
HEADER = Struct(">IBB")
WORD = Struct(">I")


def versions():
    import _bz2
    import _lzma

    from compression import zstd

    def version(module, name):
        fn = getattr(ctypes.CDLL(module.__file__), name)
        fn.restype = ctypes.c_char_p
        return fn().decode().split(",")[0]

    values = {
        "python": ".".join(map(str, sys.version_info[:3])),
        "zlib": zlib.ZLIB_RUNTIME_VERSION,
        "bzip2": version(_bz2, "BZ2_bzlibVersion"),
        "xz": version(_lzma, "lzma_version_string"),
        "zstd": zstd.zstd_version,
    }
    if tuple(values.values()) != ("3.14.10", "1.4", "1.0.8", "5.8.4", "1.6.0"):
        raise RuntimeError(f"unregistered library settings {values}")
    return values


def native(codec, data):
    if codec == 0:
        return memoryview(data).tobytes()
    if codec == 128:
        return gzip.compress(data, compresslevel=6, mtime=0)
    if codec == 129:
        return bz2.compress(data, compresslevel=9)
    if codec == 130:
        return lzma.compress(data, format=lzma.FORMAT_XZ, preset=6)
    if codec == 131:
        from compression import zstd

        return zstd.compress(data, level=3)
    raise ValueError(codec)


def unpack(codec, blob):
    if codec == 0:
        return memoryview(blob).tobytes()
    if codec == 128:
        return gzip.decompress(blob)
    if codec == 129:
        return bz2.decompress(blob)
    if codec == 130:
        return lzma.decompress(blob, format=lzma.FORMAT_XZ)
    if codec == 131:
        from compression import zstd

        return zstd.decompress(blob)
    raise ValueError(codec)


def frame(codec, data, stride):
    head = HEADER.pack(len(data), codec, STRIDES.index(stride))
    if not stride or not codec or not data:
        return head + native(codec, data)
    directory = bytearray(head)
    body = bytearray()
    for pos in range(0, len(data), stride):
        if pos:
            directory.extend(WORD.pack(len(body)))
        body.extend(native(codec, data[pos : pos + stride]))
    return bytes(directory + body)


def header(blob):
    if len(blob) < HEADER.size:
        raise ValueError("short header")
    n, codec, mode = HEADER.unpack_from(blob)
    if codec not in CODECS or mode >= len(STRIDES):
        raise ValueError("bad mode")
    stride = STRIDES[mode] if codec else 0
    count = 1 + (n - 1) // stride if stride and n else 1
    base = HEADER.size + WORD.size * (count - 1)
    if base > len(blob) or (codec == 0 and base + n != len(blob)):
        raise ValueError("truncated directory or wrong raw length")
    return n, codec, stride, count, base


def read_chunk(blob, info, index):
    n, codec, stride, count, base = info
    if not 0 <= index < count:
        raise IndexError(index)

    def bound(i):
        if not i:
            return base
        if i == count:
            return len(blob)
        return base + WORD.unpack_from(blob, HEADER.size + WORD.size * (i - 1))[0]

    start, stop = bound(index), bound(index + 1)
    if not base <= start <= stop <= len(blob):
        raise ValueError("bad restart offset")
    chunk = unpack(codec, blob[start:stop])
    expected = min(stride, n - index * stride) if stride else n
    if len(chunk) != expected:
        raise ValueError("bad expansion length")
    return chunk


def sweep(blob):
    info = header(blob)
    return b"".join(read_chunk(blob, info, i) for i in range(info[3]))


def read_at(blob, pos):
    """Return one byte as an integer, and the number of source bytes visited."""
    info = header(blob)
    n, codec, stride, _, base = info
    if not 0 <= pos < n:
        raise IndexError(pos)
    if not codec:
        return blob[base + pos], 1
    block, within = divmod(pos, stride or n)
    chunk = read_chunk(blob, info, block)
    return chunk[within], len(chunk)
