#!/usr/bin/env python3
"""Complete, independently checkable GF(2) exhaustion for ``<2,2,2>``.

The proof uses the image of the A-flattening.  If a presentation has ``r``
rank-one summands, that four-space is contained in a space spanned by at most
``r`` Segre points of ``B tensor C``.  Passing to the twelve-dimensional
quotient makes the cases for r=5,6,7 finite.  The accompanying fixed-layout
certificate records every quotient line, plane, and relevant three-space;
the verifier checks record order and recomputes every rank from the Segre
buckets.  Thus the compact JSON histogram is never treated as the proof.
"""

from __future__ import annotations

import argparse
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
import os
from pathlib import Path
import stat
import struct
import tempfile
from typing import Iterable, Iterator, Sequence

from brent import check_brent, matrix_multiplication_target, strassen_decomposition
from exact_linalg import BaseRing
from finite_normal_form import FORMAT_222, declared_orbit_rows


ROOT = Path(__file__).resolve().parent
DEFAULT_CERTIFICATE = ROOT / "gf2_exhaustion_certificate.bin"
GF2 = BaseRing.prime_field(2)
MAGIC = b"P5GF2EX1"
HEADER = struct.Struct("<8s14I")
D5 = struct.Struct("<HB")
D6 = struct.Struct("<HHHB")
D7 = struct.Struct("<7HBB")
D5_COUNT = 4_095
D6_COUNT = 2_794_155
D7_COUNT = 854_628
MAX_CERTIFICATE_BYTES = 40 * 1024 * 1024
_PATH_TYPE = type(Path("."))
SLICES = (0x0021, 0x2100, 0x0084, 0x8400)
TARGET_MASK = 0x8400008421000021


class ExhaustionError(ValueError):
    """The complete GF(2) certificate is malformed or mathematically false."""


def require(condition: bool, message: str) -> None:
    if not condition:
        raise ExhaustionError(message)


def gf2_rank(words: Iterable[int]) -> int:
    """High-pivot exact rank for bit-packed GF(2) vectors."""
    basis: dict[int, int] = {}
    for supplied in words:
        require(type(supplied) is int and supplied >= 0, "GF(2) word is malformed")
        value = supplied
        while value:
            pivot = value.bit_length() - 1
            if pivot in basis:
                value ^= basis[pivot]
            else:
                basis[pivot] = value
                break
    return len(basis)


def closure_rank(words: Iterable[int]) -> int:
    """Independent rank oracle: materialize the additive span."""
    span = {0}
    for word in words:
        expanded = span | {value ^ word for value in span}
        span = expanded
    size = len(span)
    require(size > 0 and size & (size - 1) == 0, "GF(2) span size is not a power of two")
    return size.bit_length() - 1


def _segre(v: int, w: int) -> int:
    output = 0
    for j in range(4):
        if (v >> j) & 1:
            for k in range(4):
                if (w >> k) & 1:
                    output |= 1 << (4 * j + k)
    return output


def _rref(words: Sequence[int]) -> tuple[int, ...]:
    rows = list(words)
    pivot_row = 0
    for pivot in range(15, -1, -1):
        found = next((i for i in range(pivot_row, len(rows)) if (rows[i] >> pivot) & 1), None)
        if found is None:
            continue
        rows[pivot_row], rows[found] = rows[found], rows[pivot_row]
        for index in range(len(rows)):
            if index != pivot_row and ((rows[index] >> pivot) & 1):
                rows[index] ^= rows[pivot_row]
        pivot_row += 1
    return tuple(rows[:pivot_row])


def _quotient_map() -> tuple[tuple[int, ...], tuple[int, ...]]:
    rows = _rref(SLICES)
    require(len(rows) == 4, "target A-flattening does not have rank four")
    pivots = tuple(row.bit_length() - 1 for row in rows)
    free = tuple(index for index in range(16) if index not in pivots)
    require(len(free) == 12, "target quotient does not have dimension twelve")
    return rows, free


def _qcoord(word: int, rows: Sequence[int], free: Sequence[int]) -> int:
    value = word
    for row in rows:
        pivot = row.bit_length() - 1
        if (value >> pivot) & 1:
            value ^= row
    output = 0
    for target, source in enumerate(free):
        if (value >> source) & 1:
            output |= 1 << target
    return output


def segre_buckets() -> tuple[dict[int, tuple[tuple[int, int, int], ...]], tuple[int, ...]]:
    rows, free = _quotient_map()
    buckets: dict[int, list[tuple[int, int, int]]] = defaultdict(list)
    for v in range(1, 16):
        for w in range(1, 16):
            z = _segre(v, w)
            buckets[_qcoord(z, rows, free)].append((z, v, w))
    require(0 not in buckets, "target flattening space unexpectedly contains a Segre point")
    frozen = {key: tuple(value) for key, value in buckets.items()}
    residues = tuple(sorted(frozen))
    require(len(residues) == 198, "quotient Segre support does not have 198 residues")
    require(Counter(map(len, frozen.values())) == Counter({1: 171, 2: 27}),
            "quotient Segre bucket multiplicities changed")
    return frozen, residues


def _bucket_rank(keys: Sequence[int], buckets: dict[int, tuple[tuple[int, int, int], ...]]) -> int:
    words = tuple(record[0] for key in keys for record in buckets.get(key, ()))
    primary = gf2_rank(words)
    independent = closure_rank(words)
    require(primary == independent, "independent Segre-span rank oracles disagree")
    return primary


def _planes() -> Iterator[tuple[int, int, int]]:
    for x in range(1, 4096):
        for y in range(x + 1, 4096):
            z = x ^ y
            if y < z:
                yield x, y, z


def _three_spaces(residues: Sequence[int]) -> tuple[tuple[int, ...], ...]:
    spaces: set[tuple[int, ...]] = set()
    independent_triples = 0
    for a, b, c in combinations(residues, 3):
        if gf2_rank((a, b, c)) != 3:
            continue
        independent_triples += 1
        spaces.add(tuple(sorted((a, b, c, a ^ b, a ^ c, b ^ c, a ^ b ^ c))))
    result = tuple(sorted(spaces))
    require(independent_triples == 1_273_074,
            "independent residue-triple coverage count changed")
    require(len(result) == D7_COUNT, "rank-seven quotient frontier count changed")
    return result


def _header(total: int) -> bytes:
    d5_offset = HEADER.size
    d6_offset = d5_offset + D5_COUNT * D5.size
    d7_offset = d6_offset + D6_COUNT * D6.size
    expected_total = d7_offset + D7_COUNT * D7.size
    require(total == expected_total, "certificate total size is inconsistent")
    return HEADER.pack(
        MAGIC, 1, 0x01020304, D5_COUNT, D6_COUNT, D7_COUNT,
        D5.size, D6.size, D7.size, d5_offset, d6_offset, d7_offset,
        expected_total, 0, 0,
    )


def _certificate_identity(
    metadata: os.stat_result,
) -> tuple[int, int, int, int, int]:
    return (
        metadata.st_dev, metadata.st_ino, metadata.st_size,
        metadata.st_mtime_ns, metadata.st_ctime_ns,
    )


def _safe_open_certificate(path: Path) -> tuple[int, os.stat_result]:
    require(type(path) is _PATH_TYPE, "certificate path must be an exact concrete Path")
    try:
        before = path.lstat()
    except OSError as exc:
        raise ExhaustionError(f"cannot inspect GF(2) certificate: {exc}") from exc
    require(stat.S_ISREG(before.st_mode) and not stat.S_ISLNK(before.st_mode),
            "GF(2) certificate must be a regular nonsymlink")
    expected_size = HEADER.size + D5_COUNT * D5.size + D6_COUNT * D6.size + D7_COUNT * D7.size
    require(before.st_size == expected_size and before.st_size <= MAX_CERTIFICATE_BYTES,
            "GF(2) certificate has the wrong exact size or exceeds its byte cap")
    flags = os.O_RDONLY | getattr(os, "O_CLOEXEC", 0) | getattr(os, "O_NOFOLLOW", 0)
    try:
        descriptor = os.open(path, flags)
    except OSError as exc:
        raise ExhaustionError(f"cannot safely open GF(2) certificate: {exc}") from exc
    try:
        opened = os.fstat(descriptor)
    except OSError as exc:
        os.close(descriptor)
        raise ExhaustionError(f"cannot inspect opened GF(2) certificate: {exc}") from exc
    if (not stat.S_ISREG(opened.st_mode)
            or _certificate_identity(opened) != _certificate_identity(before)):
        os.close(descriptor)
        raise ExhaustionError("GF(2) certificate changed during safe open")
    return descriptor, opened


def _require_certificate_snapshot(
    descriptor: int, opened: os.stat_result, path: Path | None = None,
) -> None:
    try:
        after = os.fstat(descriptor)
    except OSError as exc:
        raise ExhaustionError(
            f"cannot reconcile GF(2) certificate snapshot: {exc}") from exc
    require(stat.S_ISREG(after.st_mode)
            and _certificate_identity(after) == _certificate_identity(opened),
            "GF(2) certificate changed while being read")
    if path is not None:
        require(type(path) is _PATH_TYPE,
                "certificate path must be an exact concrete Path")
        try:
            final_path = path.lstat()
        except OSError as exc:
            raise ExhaustionError(
                f"cannot reconcile GF(2) certificate pathname: {exc}") from exc
        require(stat.S_ISREG(final_path.st_mode)
                and not stat.S_ISLNK(final_path.st_mode)
                and _certificate_identity(final_path)
                    == _certificate_identity(after),
                "GF(2) certificate pathname changed while being read")


def _read_exact(descriptor: int, size: int) -> bytes:
    chunks: list[bytes] = []
    remaining = size
    while remaining:
        try:
            chunk = os.read(descriptor, remaining)
        except OSError as exc:
            raise ExhaustionError(f"cannot read GF(2) certificate: {exc}") from exc
        require(bool(chunk), "GF(2) certificate is truncated")
        chunks.append(chunk)
        remaining -= len(chunk)
    return b"".join(chunks)


def _strassen_rows() -> tuple[tuple[int, int, int], ...]:
    rows = []
    for term in strassen_decomposition(GF2).terms:
        rows.append(tuple(sum(int(value) << index for index, value in enumerate(factor))
                          for factor in term.factors))
    return tuple(sorted(rows))


def _tensor_mask(rows: Sequence[tuple[int, int, int]]) -> int:
    output = 0
    for u, v, w in rows:
        for i in range(4):
            for j in range(4):
                for k in range(4):
                    if ((u >> i) & 1) and ((v >> j) & 1) and ((w >> k) & 1):
                        output ^= 1 << (16 * i + 4 * j + k)
    return output


def _coordinates(basis: Sequence[int], word: int) -> int:
    pivots: dict[int, tuple[int, int]] = {}
    for index, supplied in enumerate(basis):
        value = supplied
        combination = 1 << index
        while value:
            pivot = value.bit_length() - 1
            if pivot in pivots:
                old, old_combination = pivots[pivot]
                value ^= old
                combination ^= old_combination
            else:
                pivots[pivot] = (value, combination)
                break
    value = word
    combination = 0
    while value:
        pivot = value.bit_length() - 1
        require(pivot in pivots, "target slice is absent from certified Segre span")
        old, old_combination = pivots[pivot]
        value ^= old
        combination ^= old_combination
    return combination


def _rows_for_space(keys: Sequence[int], buckets: dict[int, tuple[tuple[int, int, int], ...]]) -> tuple[tuple[int, int, int], ...]:
    points = sorted(record for key in keys for record in buckets.get(key, ()))
    require(len(points) == 7, "rank-seven solution does not have exactly seven Segre points")
    z_basis = tuple(point[0] for point in points)
    require(gf2_rank(z_basis) == 7, "rank-seven solution Segre points are dependent")
    coordinates = tuple(_coordinates(z_basis, target_slice) for target_slice in SLICES)
    rows = []
    for index, (_, v, w) in enumerate(points):
        u = sum(((coordinate >> index) & 1) << a for a, coordinate in enumerate(coordinates))
        require(u != 0, "rank-seven solution has an inessential A factor")
        rows.append((u, v, w))
    result = tuple(sorted(rows))
    require(_tensor_mask(result) == TARGET_MASK, "rank-seven solution fails Brent coefficients")
    return result


def write_certificate(path: Path) -> None:
    require(type(path) is _PATH_TYPE and bool(path.name),
            "certificate destination must be a named exact concrete Path")
    try:
        parent_status = path.parent.lstat()
    except OSError as exc:
        raise ExhaustionError(f"cannot inspect certificate destination: {exc}") from exc
    require(stat.S_ISDIR(parent_status.st_mode) and not stat.S_ISLNK(parent_status.st_mode),
            "certificate destination parent must be a real directory")
    if path.exists() or path.is_symlink():
        destination_status = path.lstat()
        require(stat.S_ISREG(destination_status.st_mode)
                and not stat.S_ISLNK(destination_status.st_mode),
                "certificate destination may not replace a symlink or nonregular file")
    buckets, residues = segre_buckets()
    spaces = _three_spaces(residues)
    total = HEADER.size + D5_COUNT * D5.size + D6_COUNT * D6.size + D7_COUNT * D7.size
    descriptor, temporary_name = tempfile.mkstemp(
        prefix=".p5-gf2-exhaustion-", suffix=".tmp", dir=path.parent
    )
    temporary = Path(temporary_name)
    try:
        with os.fdopen(descriptor, "wb") as handle:
            handle.write(_header(total))
            for q in range(1, 4096):
                handle.write(D5.pack(q, _bucket_rank((q,), buckets)))
            for x, y, z in _planes():
                handle.write(D6.pack(x, y, z, _bucket_rank((x, y, z), buckets)))
            for keys in spaces:
                point_count = sum(len(buckets.get(key, ())) for key in keys)
                handle.write(D7.pack(*keys, point_count, _bucket_rank(keys, buckets)))
            require(handle.tell() == total, "generated GF(2) certificate has the wrong size")
            handle.flush()
            os.fsync(handle.fileno())
        os.replace(temporary, path)
    finally:
        if temporary.exists():
            temporary.unlink()


def verify_certificate(path: Path = DEFAULT_CERTIFICATE) -> dict[str, object]:
    buckets, residues = segre_buckets()
    spaces = _three_spaces(residues)
    descriptor, opened = _safe_open_certificate(path)
    size = opened.st_size
    digest = sha256()

    def read(size_: int) -> bytes:
        raw = _read_exact(descriptor, size_)
        digest.update(raw)
        return raw

    try:
        header = read(HEADER.size)
        expected_total = HEADER.size + D5_COUNT * D5.size + D6_COUNT * D6.size + D7_COUNT * D7.size
        require(header == _header(expected_total) and size == expected_total,
                "GF(2) certificate header or exact size changed")
        d5_hist: Counter[int] = Counter()
        for expected_q in range(1, 4096):
            q, supplied_rank = D5.unpack(read(D5.size))
            require(q == expected_q, "GF(2) line record is omitted, duplicated, or reordered")
            recomputed = _bucket_rank((q,), buckets)
            require(supplied_rank == recomputed, "GF(2) line obstruction rank is corrupt")
            d5_hist[recomputed] += 1
        d6_hist: Counter[int] = Counter()
        plane_count = 0
        for expected in _planes():
            x, y, z, supplied_rank = D6.unpack(read(D6.size))
            require((x, y, z) == expected, "GF(2) plane record is omitted, duplicated, or reordered")
            recomputed = _bucket_rank(expected, buckets)
            require(supplied_rank == recomputed, "GF(2) plane obstruction rank is corrupt")
            d6_hist[recomputed] += 1
            plane_count += 1
        require(plane_count == D6_COUNT, "GF(2) plane universe count changed")
        d7_hist: Counter[tuple[int, int]] = Counter()
        solutions: list[tuple[tuple[int, int, int], ...]] = []
        for expected in spaces:
            record = D7.unpack(read(D7.size))
            keys = tuple(record[:7])
            supplied_count, supplied_rank = record[7:]
            require(keys == expected, "GF(2) three-space record is omitted, duplicated, or reordered")
            recomputed_count = sum(len(buckets.get(key, ())) for key in keys)
            recomputed_rank = _bucket_rank(keys, buckets)
            require((supplied_count, supplied_rank) == (recomputed_count, recomputed_rank),
                    "GF(2) three-space point count or obstruction rank is corrupt")
            d7_hist[(recomputed_count, recomputed_rank)] += 1
            if recomputed_rank == 7:
                solutions.append(_rows_for_space(keys, buckets))
        try:
            trailing = os.read(descriptor, 1)
        except OSError as exc:
            raise ExhaustionError(f"cannot finish GF(2) certificate read: {exc}") from exc
        require(not trailing, "GF(2) certificate has trailing bytes")
        _require_certificate_snapshot(descriptor, opened, path)
    finally:
        try:
            os.close(descriptor)
        except OSError:
            pass

    orbit = declared_orbit_rows(strassen_decomposition(GF2), FORMAT_222)
    require(len(orbit) == 36 and len(set(orbit)) == 36, "Strassen GF(2) orbit is not 36 distinct presentations")
    require(tuple(sorted(solutions)) == tuple(sorted(orbit)),
            "complete rank-seven solutions do not equal the Strassen orbit")
    target = matrix_multiplication_target(FORMAT_222, GF2)
    require(check_brent(strassen_decomposition(GF2), target).valid,
            "registered GF(2) Strassen witness fails Brent")
    require(_tensor_mask(_strassen_rows()) == TARGET_MASK,
            "independent target mask changed")
    typed_target_mask = sum(1 << (16 * coordinate[0] + 4 * coordinate[1] + coordinate[2])
                            for coordinate, value in target.tensor.entries if value)
    typed_slices = tuple(sum(1 << (4 * b + c)
                             for (a_, b, c), value in target.tensor.entries
                             if a_ == a and value)
                         for a in range(4))
    require(typed_target_mask == TARGET_MASK and typed_slices == SLICES,
            "free bit-mask constants are not bound to the typed matrix-multiplication target")
    expected_d5 = Counter({0: 3_897, 1: 171, 2: 27})
    expected_d6 = Counter({0: 2_407_230, 1: 319_068, 2: 63_402, 3: 4_167, 4: 288})
    expected_d7 = Counter({
        (3, 3): 473_064, (4, 3): 61_488, (4, 4): 219_834,
        (5, 3): 3_384, (5, 4): 46_872, (5, 5): 19_818,
        (6, 4): 7_236, (6, 5): 14_256, (6, 6): 342,
        (7, 3): 180, (7, 4): 540, (7, 5): 5_508, (7, 6): 648, (7, 7): 36,
        (8, 5): 324, (8, 6): 432, (9, 4): 63, (9, 5): 252,
        (9, 6): 216, (10, 6): 27, (11, 5): 108,
    })
    require(d5_hist == expected_d5 and d6_hist == expected_d6 and d7_hist == expected_d7,
            "complete GF(2) obstruction histograms changed")
    require(max(d5_hist) == 2 < 5 and max(d6_hist) == 4 < 6,
            "line/plane Segre spans no longer exclude ranks five and six")
    require(all(span_rank <= 7 for (_, span_rank), count in d7_hist.items() if count)
            and d7_hist[(7, 7)] == 36,
            "rank-seven quotient frontier has an unaccounted Segre-span case")
    faithful_actions = 6 ** 3 * 6
    stabilizer = faithful_actions // len(orbit)
    require(faithful_actions == 1296 and stabilizer == 36,
            "faithful action or presentation stabilizer order changed")
    ordered_count = len(solutions) * 5_040
    require(ordered_count == 181_440, "ordered rank-seven presentation count changed")
    return {
        "schema": "P5-GF2-EXHAUSTION-V1",
        "certificate": path.name,
        "certificate_sha256": digest.hexdigest(),
        "certificate_bytes": size,
        "target_tensor_mask_hex": f"0x{TARGET_MASK:016x}",
        "flattening_rank": 4,
        "quotient_dimension": 12,
        "segre_points": 225,
        "quotient_nonempty_residues": 198,
        "quotient_bucket_size_histogram": {"1": 171, "2": 27},
        "line_count": D5_COUNT,
        "line_segre_span_rank_histogram": {str(k): d5_hist[k] for k in sorted(d5_hist)},
        "plane_count": D6_COUNT,
        "plane_segre_span_rank_histogram": {str(k): d6_hist[k] for k in sorted(d6_hist)},
        "three_space_count": D7_COUNT,
        "three_space_point_rank_histogram": {
            f"{points},{rank}": d7_hist[(points, rank)]
            for points, rank in sorted(d7_hist)
        },
        "rank_at_most_6_presentations": 0,
        "rank_7_unordered_presentations": 36,
        "rank_7_ordered_presentations": ordered_count,
        "rank_7_declared_action_orbits": 1,
        "faithful_ambient_action_order": faithful_actions,
        "presentation_stabilizer_order": stabilizer,
        "rejected_ambient_action_order_premise": 2592,
        "rank_oracles": ["high-pivot elimination", "additive-span closure"],
        "coverage_argument": (
            "For any r-term presentation, the target four-slice space S lies in the "
            "span W of its B tensor C Segre points. Flattening rank four excludes r<4; "
            "r=4 would force W=S, but quotient residue zero has no Segre point. "
            "Lines and planes in W/S have "
            "complete maximum Segre-span ranks 2<5 and 4<6, excluding r<=6. "
            "Minimal r=7 therefore forces dim(W)=7 and dim(W/S)=3. Every Segre "
            "point of W occurs in the enumerated buckets over that quotient "
            "three-space; a bucket union of rank >7 cannot lie in W, while each "
            "rank-7 union is solved coefficientwise and is one of the 36 rows."
        ),
    }


def main() -> None:
    parser = argparse.ArgumentParser()
    parser.add_argument("--write-certificate", action="store_true")
    parser.add_argument("--certificate", type=Path, default=DEFAULT_CERTIFICATE)
    arguments = parser.parse_args()
    if arguments.write_certificate:
        write_certificate(arguments.certificate)
    report = verify_certificate(arguments.certificate)
    for key, value in report.items():
        print(f"{key}: {value}")


if __name__ == "__main__":
    main()
