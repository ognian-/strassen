"""Pinned, offline-first importer for the four classic JKU rank-23 schemes.

The repository contains only a closed provenance manifest and this verifier.
Coefficient files live in a caller-selected external, content-addressed cache.
Import and verification functions never access the network.  Network access is
available only through the explicitly named :func:`fetch_scheme` and
:func:`fetch_corpus` functions.

The JKU ``.exp`` files use a trace convention: the third source factor pairs
with ``c_ki``.  The internal matrix-multiplication tensor uses output
coordinates ``c_ik``.  Every import therefore transposes the third factor and
then checks all 729 Brent coefficients over ``Z``.
"""

from __future__ import annotations

from collections.abc import Mapping as MappingABC
from dataclasses import dataclass
from fractions import Fraction
from hashlib import sha256
from itertools import islice, product
import json
import os
from pathlib import Path
import re
import stat
import tempfile
from typing import ClassVar
from urllib.error import HTTPError, URLError
from urllib.request import HTTPRedirectHandler, Request, build_opener

from exact_linalg import BaseRing, ExactArithmeticError, Scalar, Z
from scheme_io import canonical_matrix_format
from tensor_scheme import (
    AnalysisContext,
    Decomposition,
    FactorSpace,
    MatrixFormat,
    RankOneTerm,
    TensorSpace,
)


REPOSITORY_ROOT = Path(__file__).resolve().parent
DEFAULT_MANIFEST_PATH = REPOSITORY_ROOT / "data" / "n3" / "manifest.json"
CANONICAL_ENTRY_ORDER = (
    "courtois-bard-hulme",
    "laderman",
    "oh-kim-moon",
    "smirnov",
)
N3_FORMAT = MatrixFormat(3, 3, 3)
N3_MATRIX_FORMAT_LABEL = canonical_matrix_format(N3_FORMAT)
N3_FACTOR_DIMENSIONS = (9, 9, 9)
N3_TERM_COUNT = 23
N3_BRENT_EQUATION_COUNT = 729
N3_COEFFICIENT_SET = (-1, 0, 1)
N3_FORMAT_ID = "jku_exp_trace_abc_v1"
N3_SOURCE_TRACE_IDENTITY = "sum A(a)B(b)C(c)=sum_{i,j,k} a_ij b_jk c_ki"
N3_INTERNAL_TARGET_IDENTITY = "sum_{i,j,k} a_ij b_jk c_ik"
N3_THIRD_FACTOR_TRANSFORM = (
    "W_internal[i,k]=C_source[k,i] (mandatory transpose)"
)
MAX_MANIFEST_BYTES = 64 * 1024
MAX_DOWNLOAD_BYTES = 4097
MAX_LINE_BYTES = 256
EXPECTED_UNTRANSPOSED_BRENT_FAILURES = 36
MAX_JSON_TEXT_LENGTH = 4096
CORPUS_ID = "jku-classic-rank23-2026-08-07"
CATALOGUE_BASE_URL = (
    "http://www.algebra.uni-linz.ac.at/research/matrix-multiplication/"
)
CATALOGUE_ABOUT_URL = CATALOGUE_BASE_URL + "about.html"
FORMAT_REFERENCE_URL = (
    "http://www.algebra.uni-linz.ac.at/people/mkauers/publications/heule19.pdf"
)
RETRIEVED_ON = "2026-08-07"
LAST_MODIFIED = "Thu, 06 Aug 2020 01:03:31 GMT"


class N3CorpusError(ValueError):
    """Base class for a malformed N3 corpus operation."""


class N3ManifestError(N3CorpusError):
    """The closed corpus manifest is missing, malformed, or changed."""


class N3CacheMissingError(N3CorpusError):
    """The requested pinned object is absent from the external cache."""


class N3CacheCorruptError(N3CorpusError):
    """A cache object exists but fails identity, syntax, or mathematics."""


class N3FetchError(N3CorpusError):
    """An explicit network fetch violated the pinned transport contract."""


def _citation_data(
    authors: list[str],
    title: str,
    bibliographic_record: str,
    year: int,
    doi: str,
) -> dict[str, object]:
    return {
        "authors": authors,
        "title": title,
        "bibliographic_record": bibliographic_record,
        "year": year,
        "doi": doi,
    }


def _entry_data(
    entry_id: str,
    name: str,
    digest: str,
    content_length: int,
    etag: str,
    expansion_weight: int,
    citation: dict[str, object],
) -> dict[str, object]:
    stem = CATALOGUE_BASE_URL + "schemes/classic/" + entry_id
    return {
        "id": entry_id,
        "name": name,
        "source_url": stem + ".exp",
        "metadata_url": stem + ".main.html",
        "retrieved_on": RETRIEVED_ON,
        "sha256": digest,
        "content_length": content_length,
        "etag": etag,
        "last_modified": LAST_MODIFIED,
        "source_ring": "Z",
        "term_count": N3_TERM_COUNT,
        "coefficient_set": list(N3_COEFFICIENT_SET),
        "expansion_weight": expansion_weight,
        "license_status": "unknown",
        "redistribution_permission": "not_found",
        "local_fixture": None,
        "lift_status": "verified_integral_parent_required_before_base_change",
        "citation": citation,
    }


_EXPECTED_ENTRY_DATA = (
    _entry_data(
        "courtois-bard-hulme",
        "Courtois-Bard-Hulme",
        "6a1445b377c9e8ccd2c393972162204d1cb48cafe237749f8e777394fffb695e",
        997,
        '"3e5-5ac2b0e893ec0"',
        263,
        _citation_data(
            ["Nicolas T. Courtois", "Gregory V. Bard", "Daniel Hulme"],
            "A New General-Purpose Method to Multiply 3x3 Matrices Using Only 23 Multiplications",
            "CoRR abs/1108.2830 (2011)",
            2011,
            "10.48550/arXiv.1108.2830",
        ),
    ),
    _entry_data(
        "laderman",
        "Laderman",
        "6ef8c30ae29570e24435aeb7e268dff8263f63eedd75a5234e5db78b7429e6e1",
        933,
        '"3a5-5ac2b0e893ec0"',
        219,
        _citation_data(
            ["Julian D. Laderman"],
            "A noncommutative algorithm for multiplying 3 x 3 matrices using 23 multiplications",
            "Bulletin of the American Mathematical Society 82(1):126-128 (1976)",
            1976,
            "10.1090/S0002-9904-1976-13988-2",
        ),
    ),
    _entry_data(
        "oh-kim-moon",
        "Oh-Kim-Moon",
        "dc553d6a57a7c1df78489410a9512a9e08065576884ef86e113cdddff92ff87b",
        1128,
        '"468-5ac2b0e893ec0"',
        403,
        _citation_data(
            ["Jinsoo Oh", "Jin Kim", "Byung-Ro Moon"],
            "On the inequivalence of bilinear algorithms for 3x3 matrix multiplication",
            "Information Processing Letters 113(17):640-645 (2013)",
            2013,
            "10.1016/j.ipl.2013.05.011",
        ),
    ),
    _entry_data(
        "smirnov",
        "Smirnov",
        "9d17465cc4b804c4d3de505b69323f82795a1a3615aa1f929fd1e7698d01ac54",
        840,
        '"348-5ac2b0e893ec0"',
        163,
        _citation_data(
            ["A. V. Smirnov"],
            "The bilinear complexity and practical algorithms for matrix multiplication",
            "Computational Mathematics and Mathematical Physics 53(12):1781-1795 (2013)",
            2013,
            "10.1134/S0965542513120129",
        ),
    ),
)


_EXPECTED_MANIFEST_DATA: dict[str, object] = {
    "schema_version": 1,
    "kind": "pinned_n3_integer_scheme_corpus",
    "corpus_id": CORPUS_ID,
    "catalogue": {
        "base_url": CATALOGUE_BASE_URL,
        "about_url": CATALOGUE_ABOUT_URL,
        "format_reference_url": FORMAT_REFERENCE_URL,
        "retrieved_on": RETRIEVED_ON,
    },
    "format": {
        "format_id": N3_FORMAT_ID,
        "source_ring": "Z",
        "matrix_format": N3_MATRIX_FORMAT_LABEL,
        "factor_dimensions": list(N3_FACTOR_DIMENSIONS),
        "term_count": N3_TERM_COUNT,
        "brent_equation_count": N3_BRENT_EQUATION_COUNT,
        "coefficient_set": list(N3_COEFFICIENT_SET),
        "text_encoding": "ASCII",
        "line_endings": "LF",
        "final_newline_required": True,
        "line_count": N3_TERM_COUNT,
        "max_line_bytes": MAX_LINE_BYTES,
        "line_grammar": (
            "(integer linear form in a11..a33)*(integer linear form in "
            "b11..b33)*(integer linear form in c11..c33)"
        ),
        "source_trace_identity": N3_SOURCE_TRACE_IDENTITY,
        "internal_target_identity": N3_INTERNAL_TARGET_IDENTITY,
        "third_factor_transform": N3_THIRD_FACTOR_TRANSFORM,
    },
    "cache_policy": {
        "network_access": "explicit_fetch_only",
        "content_address_algorithm": "sha256",
        "cache_filename_template": "{sha256}.exp",
        "repository_coefficient_fixtures": "forbidden",
        "max_download_bytes": MAX_DOWNLOAD_BYTES,
        "redirect_policy": "reject",
        "request_accept_encoding": "identity",
        "atomic_install": True,
    },
    "entries": list(_EXPECTED_ENTRY_DATA),
}


def _strict_text(value: object, label: str, error: type[N3CorpusError]) -> str:
    if (type(value) is not str or not value.strip()
            or len(value) > MAX_JSON_TEXT_LENGTH):
        raise error(f"{label} must be a nonempty bounded exact string")
    return value


def _require_expected_json(
    actual: object,
    expected: object,
    path: str = "manifest",
) -> None:
    """Check a JSON-like tree without invoking equality on untyped values."""

    if type(expected) is dict:
        if type(actual) is not dict:
            raise N3ManifestError(f"{path} must be an exact JSON object")
        if any(type(key) is not str for key in actual):
            raise N3ManifestError(f"{path} contains a non-string key")
        if set(actual) != set(expected):
            raise N3ManifestError(f"{path} has missing or extra fields")
        for key, expected_value in expected.items():
            _require_expected_json(actual[key], expected_value, f"{path}.{key}")
        return
    if type(expected) is list:
        if type(actual) is not list or len(actual) != len(expected):
            raise N3ManifestError(f"{path} has the wrong exact array shape")
        for index, (actual_value, expected_value) in enumerate(zip(actual, expected)):
            _require_expected_json(
                actual_value, expected_value, f"{path}[{index}]"
            )
        return
    if expected is None:
        if actual is not None:
            raise N3ManifestError(f"{path} must be null")
        return
    if type(expected) is bool:
        if type(actual) is not bool or actual is not expected:
            raise N3ManifestError(f"{path} has the wrong boolean value")
        return
    if type(expected) is int:
        if type(actual) is not int or actual != expected:
            raise N3ManifestError(f"{path} has the wrong integer value")
        return
    if type(expected) is str:
        if type(actual) is not str or len(actual) > MAX_JSON_TEXT_LENGTH:
            raise N3ManifestError(f"{path} must be a bounded exact string")
        if actual != expected:
            raise N3ManifestError(f"{path} differs from the pinned value")
        return
    raise N3ManifestError(f"{path} uses an unsupported schema primitive")


@dataclass(frozen=True)
class N3Citation:
    authors: tuple[str, ...]
    title: str
    bibliographic_record: str
    year: int
    doi: str

    def __post_init__(self) -> None:
        if (type(self.authors) is not tuple or not self.authors
                or any(type(value) is not str or not value.strip()
                       for value in self.authors)
                or type(self.year) is not int or not 1900 <= self.year <= 2100):
            raise N3ManifestError("citation storage is malformed")
        _strict_text(self.title, "citation title", N3ManifestError)
        _strict_text(
            self.bibliographic_record, "citation record", N3ManifestError
        )
        _strict_text(self.doi, "citation DOI", N3ManifestError)

    def to_data(self) -> dict[str, object]:
        return {
            "authors": list(self.authors),
            "title": self.title,
            "bibliographic_record": self.bibliographic_record,
            "year": self.year,
            "doi": self.doi,
        }


@dataclass(frozen=True)
class N3CorpusEntry:
    entry_id: str
    name: str
    source_url: str
    metadata_url: str
    retrieved_on: str
    sha256: str
    content_length: int
    etag: str
    last_modified: str
    source_ring: str
    term_count: int
    coefficient_set: tuple[int, int, int]
    expansion_weight: int
    license_status: str
    redistribution_permission: str
    local_fixture: None
    lift_status: str
    citation: N3Citation

    def __post_init__(self) -> None:
        for value, label in (
            (self.entry_id, "entry ID"),
            (self.name, "entry name"),
            (self.source_url, "source URL"),
            (self.metadata_url, "metadata URL"),
            (self.retrieved_on, "retrieval date"),
            (self.sha256, "SHA-256"),
            (self.etag, "ETag"),
            (self.last_modified, "Last-Modified"),
            (self.source_ring, "source ring"),
            (self.license_status, "license status"),
            (self.redistribution_permission, "redistribution permission"),
            (self.lift_status, "lift status"),
        ):
            _strict_text(value, label, N3ManifestError)
        if (self.entry_id not in CANONICAL_ENTRY_ORDER
                or not self.source_url.startswith(CATALOGUE_BASE_URL)
                or not self.metadata_url.startswith(CATALOGUE_BASE_URL)
                or not re.fullmatch(r"[0-9a-f]{64}", self.sha256)
                or type(self.content_length) is not int
                or not 1 <= self.content_length < MAX_DOWNLOAD_BYTES
                or self.source_ring != "Z"
                or type(self.term_count) is not int
                or self.term_count != N3_TERM_COUNT
                or type(self.coefficient_set) is not tuple
                or any(type(value) is not int for value in self.coefficient_set)
                or self.coefficient_set != N3_COEFFICIENT_SET
                or type(self.expansion_weight) is not int
                or self.expansion_weight < N3_TERM_COUNT * 3
                or self.license_status != "unknown"
                or self.redistribution_permission != "not_found"
                or self.local_fixture is not None
                or type(self.citation) is not N3Citation):
            raise N3ManifestError("corpus entry storage is malformed")

    @property
    def id(self) -> str:
        return self.entry_id

    @property
    def cache_filename(self) -> str:
        return f"{self.sha256}.exp"

    def to_data(self) -> dict[str, object]:
        return {
            "id": self.entry_id,
            "name": self.name,
            "source_url": self.source_url,
            "metadata_url": self.metadata_url,
            "retrieved_on": self.retrieved_on,
            "sha256": self.sha256,
            "content_length": self.content_length,
            "etag": self.etag,
            "last_modified": self.last_modified,
            "source_ring": self.source_ring,
            "term_count": self.term_count,
            "coefficient_set": list(self.coefficient_set),
            "expansion_weight": self.expansion_weight,
            "license_status": self.license_status,
            "redistribution_permission": self.redistribution_permission,
            "local_fixture": None,
            "lift_status": self.lift_status,
            "citation": self.citation.to_data(),
        }


@dataclass(frozen=True)
class N3Catalogue:
    base_url: str
    about_url: str
    format_reference_url: str
    retrieved_on: str

    def __post_init__(self) -> None:
        for value in (
            self.base_url, self.about_url, self.format_reference_url,
            self.retrieved_on,
        ):
            _strict_text(value, "catalogue field", N3ManifestError)

    def to_data(self) -> dict[str, object]:
        return {
            "base_url": self.base_url,
            "about_url": self.about_url,
            "format_reference_url": self.format_reference_url,
            "retrieved_on": self.retrieved_on,
        }


@dataclass(frozen=True)
class N3FormatContract:
    format_id: str
    source_ring: str
    matrix_format: str
    factor_dimensions: tuple[int, int, int]
    term_count: int
    brent_equation_count: int
    coefficient_set: tuple[int, int, int]
    text_encoding: str
    line_endings: str
    final_newline_required: bool
    line_count: int
    max_line_bytes: int
    line_grammar: str
    source_trace_identity: str
    internal_target_identity: str
    third_factor_transform: str

    def __post_init__(self) -> None:
        if (type(self.factor_dimensions) is not tuple
                or any(type(value) is not int for value in self.factor_dimensions)
                or self.factor_dimensions != N3_FACTOR_DIMENSIONS
                or type(self.coefficient_set) is not tuple
                or any(type(value) is not int for value in self.coefficient_set)
                or self.coefficient_set != N3_COEFFICIENT_SET
                or type(self.term_count) is not int
                or self.term_count != N3_TERM_COUNT
                or type(self.brent_equation_count) is not int
                or self.brent_equation_count != N3_BRENT_EQUATION_COUNT
                or type(self.final_newline_required) is not bool
                or self.final_newline_required is not True
                or type(self.line_count) is not int
                or self.line_count != N3_TERM_COUNT
                or type(self.max_line_bytes) is not int
                or self.max_line_bytes != MAX_LINE_BYTES):
            raise N3ManifestError("format-contract storage is malformed")
        for value in (
            self.format_id, self.source_ring, self.matrix_format,
            self.text_encoding, self.line_endings, self.line_grammar,
            self.source_trace_identity, self.internal_target_identity,
            self.third_factor_transform,
        ):
            _strict_text(value, "format-contract field", N3ManifestError)

    def to_data(self) -> dict[str, object]:
        return {
            "format_id": self.format_id,
            "source_ring": self.source_ring,
            "matrix_format": self.matrix_format,
            "factor_dimensions": list(self.factor_dimensions),
            "term_count": self.term_count,
            "brent_equation_count": self.brent_equation_count,
            "coefficient_set": list(self.coefficient_set),
            "text_encoding": self.text_encoding,
            "line_endings": self.line_endings,
            "final_newline_required": self.final_newline_required,
            "line_count": self.line_count,
            "max_line_bytes": self.max_line_bytes,
            "line_grammar": self.line_grammar,
            "source_trace_identity": self.source_trace_identity,
            "internal_target_identity": self.internal_target_identity,
            "third_factor_transform": self.third_factor_transform,
        }


@dataclass(frozen=True)
class N3CachePolicy:
    network_access: str
    content_address_algorithm: str
    cache_filename_template: str
    repository_coefficient_fixtures: str
    max_download_bytes: int
    redirect_policy: str
    request_accept_encoding: str
    atomic_install: bool

    def __post_init__(self) -> None:
        for value in (
            self.network_access, self.content_address_algorithm,
            self.cache_filename_template, self.repository_coefficient_fixtures,
            self.redirect_policy, self.request_accept_encoding,
        ):
            _strict_text(value, "cache-policy field", N3ManifestError)
        if (type(self.max_download_bytes) is not int
                or self.max_download_bytes != MAX_DOWNLOAD_BYTES
                or type(self.atomic_install) is not bool
                or self.atomic_install is not True):
            raise N3ManifestError("cache-policy storage is malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "network_access": self.network_access,
            "content_address_algorithm": self.content_address_algorithm,
            "cache_filename_template": self.cache_filename_template,
            "repository_coefficient_fixtures": self.repository_coefficient_fixtures,
            "max_download_bytes": self.max_download_bytes,
            "redirect_policy": self.redirect_policy,
            "request_accept_encoding": self.request_accept_encoding,
            "atomic_install": self.atomic_install,
        }


@dataclass(frozen=True)
class N3CorpusManifest:
    schema_version: int
    kind: str
    corpus_id: str
    catalogue: N3Catalogue
    format_contract: N3FormatContract
    cache_policy: N3CachePolicy
    entries: tuple[N3CorpusEntry, ...]

    def __post_init__(self) -> None:
        if (type(self.schema_version) is not int or self.schema_version != 1
                or type(self.kind) is not str
                or self.kind != "pinned_n3_integer_scheme_corpus"
                or type(self.corpus_id) is not str or self.corpus_id != CORPUS_ID
                or type(self.catalogue) is not N3Catalogue
                or type(self.format_contract) is not N3FormatContract
                or type(self.cache_policy) is not N3CachePolicy
                or type(self.entries) is not tuple
                or len(self.entries) != 4
                or any(type(entry) is not N3CorpusEntry for entry in self.entries)
                or tuple(entry.entry_id for entry in self.entries)
                != CANONICAL_ENTRY_ORDER):
            raise N3ManifestError("corpus-manifest storage is malformed")

    @property
    def format(self) -> N3FormatContract:
        return self.format_contract

    def entry(self, entry_id: object) -> N3CorpusEntry:
        if type(entry_id) is not str or entry_id not in CANONICAL_ENTRY_ORDER:
            raise N3ManifestError("unknown or malformed N3 corpus entry ID")
        for entry in self.entries:
            if entry.entry_id == entry_id:
                return entry
        raise N3ManifestError("pinned N3 corpus entry is absent")

    def to_data(self) -> dict[str, object]:
        data = {
            "schema_version": self.schema_version,
            "kind": self.kind,
            "corpus_id": self.corpus_id,
            "catalogue": self.catalogue.to_data(),
            "format": self.format_contract.to_data(),
            "cache_policy": self.cache_policy.to_data(),
            "entries": [entry.to_data() for entry in self.entries],
        }
        _require_expected_json(data, _EXPECTED_MANIFEST_DATA)
        return data


def _citation_from_data(data: dict[str, object]) -> N3Citation:
    return N3Citation(
        tuple(data["authors"]),  # type: ignore[arg-type]
        data["title"],  # type: ignore[arg-type]
        data["bibliographic_record"],  # type: ignore[arg-type]
        data["year"],  # type: ignore[arg-type]
        data["doi"],  # type: ignore[arg-type]
    )


def _entry_from_data(data: dict[str, object]) -> N3CorpusEntry:
    return N3CorpusEntry(
        data["id"],  # type: ignore[arg-type]
        data["name"],  # type: ignore[arg-type]
        data["source_url"],  # type: ignore[arg-type]
        data["metadata_url"],  # type: ignore[arg-type]
        data["retrieved_on"],  # type: ignore[arg-type]
        data["sha256"],  # type: ignore[arg-type]
        data["content_length"],  # type: ignore[arg-type]
        data["etag"],  # type: ignore[arg-type]
        data["last_modified"],  # type: ignore[arg-type]
        data["source_ring"],  # type: ignore[arg-type]
        data["term_count"],  # type: ignore[arg-type]
        tuple(data["coefficient_set"]),  # type: ignore[arg-type]
        data["expansion_weight"],  # type: ignore[arg-type]
        data["license_status"],  # type: ignore[arg-type]
        data["redistribution_permission"],  # type: ignore[arg-type]
        data["local_fixture"],  # type: ignore[arg-type]
        data["lift_status"],  # type: ignore[arg-type]
        _citation_from_data(data["citation"]),  # type: ignore[arg-type]
    )


def _manifest_from_data(data: dict[str, object]) -> N3CorpusManifest:
    catalogue = data["catalogue"]
    format_data = data["format"]
    policy = data["cache_policy"]
    if type(catalogue) is not dict or type(format_data) is not dict \
            or type(policy) is not dict:
        raise N3ManifestError("manifest nested objects are malformed")
    return N3CorpusManifest(
        data["schema_version"],  # type: ignore[arg-type]
        data["kind"],  # type: ignore[arg-type]
        data["corpus_id"],  # type: ignore[arg-type]
        N3Catalogue(
            catalogue["base_url"],  # type: ignore[arg-type]
            catalogue["about_url"],  # type: ignore[arg-type]
            catalogue["format_reference_url"],  # type: ignore[arg-type]
            catalogue["retrieved_on"],  # type: ignore[arg-type]
        ),
        N3FormatContract(
            format_data["format_id"],  # type: ignore[arg-type]
            format_data["source_ring"],  # type: ignore[arg-type]
            format_data["matrix_format"],  # type: ignore[arg-type]
            tuple(format_data["factor_dimensions"]),  # type: ignore[arg-type]
            format_data["term_count"],  # type: ignore[arg-type]
            format_data["brent_equation_count"],  # type: ignore[arg-type]
            tuple(format_data["coefficient_set"]),  # type: ignore[arg-type]
            format_data["text_encoding"],  # type: ignore[arg-type]
            format_data["line_endings"],  # type: ignore[arg-type]
            format_data["final_newline_required"],  # type: ignore[arg-type]
            format_data["line_count"],  # type: ignore[arg-type]
            format_data["max_line_bytes"],  # type: ignore[arg-type]
            format_data["line_grammar"],  # type: ignore[arg-type]
            format_data["source_trace_identity"],  # type: ignore[arg-type]
            format_data["internal_target_identity"],  # type: ignore[arg-type]
            format_data["third_factor_transform"],  # type: ignore[arg-type]
        ),
        N3CachePolicy(
            policy["network_access"],  # type: ignore[arg-type]
            policy["content_address_algorithm"],  # type: ignore[arg-type]
            policy["cache_filename_template"],  # type: ignore[arg-type]
            policy["repository_coefficient_fixtures"],  # type: ignore[arg-type]
            policy["max_download_bytes"],  # type: ignore[arg-type]
            policy["redirect_policy"],  # type: ignore[arg-type]
            policy["request_accept_encoding"],  # type: ignore[arg-type]
            policy["atomic_install"],  # type: ignore[arg-type]
        ),
        tuple(_entry_from_data(value) for value in data["entries"]),  # type: ignore[arg-type]
    )


def validate_n3_manifest(data: object) -> N3CorpusManifest:
    """Validate and canonically rebuild the closed manifest object."""

    _require_expected_json(data, _EXPECTED_MANIFEST_DATA)
    return _manifest_from_data(data)  # type: ignore[arg-type]


_PATH_TYPE = type(Path("."))


def _path(value: object, label: str, error: type[N3CorpusError]) -> Path:
    if type(value) is _PATH_TYPE:
        return value  # type: ignore[return-value]
    if type(value) is str and value and "\x00" not in value:
        return Path(value)
    raise error(f"{label} must be an exact string or pathlib path")


def _read_regular_file(
    path: Path,
    cap: int,
    *,
    missing_error: type[N3CorpusError],
    corrupt_error: type[N3CorpusError],
) -> bytes:
    flags = os.O_RDONLY
    if hasattr(os, "O_NOFOLLOW"):
        flags |= os.O_NOFOLLOW
    try:
        descriptor = os.open(path, flags)
    except FileNotFoundError as exc:
        raise missing_error(f"file is missing: {path}") from exc
    except OSError as exc:
        raise corrupt_error(f"file cannot be opened safely: {path}") from exc
    try:
        info = os.fstat(descriptor)
        if not stat.S_ISREG(info.st_mode):
            raise corrupt_error(f"path is not a regular file: {path}")
        chunks = []
        total = 0
        while True:
            chunk = os.read(descriptor, min(1024, cap + 1 - total))
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
            if total > cap:
                raise corrupt_error(f"file exceeds its hard byte ceiling: {path}")
        return b"".join(chunks)
    except N3CorpusError:
        raise
    except OSError as exc:
        raise corrupt_error(f"file read failed: {path}") from exc
    finally:
        os.close(descriptor)


def _json_pairs(pairs: list[tuple[str, object]]) -> dict[str, object]:
    output: dict[str, object] = {}
    for key, value in pairs:
        if type(key) is not str or key in output:
            raise N3ManifestError("manifest JSON has a duplicate or invalid key")
        output[key] = value
    return output


def load_n3_manifest(
    path: object = DEFAULT_MANIFEST_PATH,
) -> N3CorpusManifest:
    """Load the pinned manifest only; this function never accesses the network."""

    manifest_path = _path(path, "manifest path", N3ManifestError)
    payload = _read_regular_file(
        manifest_path,
        MAX_MANIFEST_BYTES,
        missing_error=N3ManifestError,
        corrupt_error=N3ManifestError,
    )
    try:
        text = payload.decode("utf-8", errors="strict")
        data = json.loads(
            text,
            object_pairs_hook=_json_pairs,
            parse_constant=lambda value: (_ for _ in ()).throw(
                N3ManifestError(f"manifest JSON constant {value!r} is forbidden")
            ),
        )
    except N3ManifestError:
        raise
    except (UnicodeDecodeError, json.JSONDecodeError, TypeError, ValueError) as exc:
        raise N3ManifestError("manifest is not strict UTF-8 JSON") from exc
    return validate_n3_manifest(data)


def _canonical_entry(value: object) -> N3CorpusEntry:
    if type(value) is not N3CorpusEntry:
        raise N3ManifestError("corpus entry requires its exact record type")
    try:
        citation = value.citation
        if type(citation) is not N3Citation:
            raise N3ManifestError("entry citation requires its exact record type")
        rebuilt = N3CorpusEntry(
            value.entry_id,
            value.name,
            value.source_url,
            value.metadata_url,
            value.retrieved_on,
            value.sha256,
            value.content_length,
            value.etag,
            value.last_modified,
            value.source_ring,
            value.term_count,
            value.coefficient_set,
            value.expansion_weight,
            value.license_status,
            value.redistribution_permission,
            value.local_fixture,
            value.lift_status,
            N3Citation(
                citation.authors,
                citation.title,
                citation.bibliographic_record,
                citation.year,
                citation.doi,
            ),
        )
        expected = _EXPECTED_ENTRY_DATA[
            CANONICAL_ENTRY_ORDER.index(rebuilt.entry_id)
        ]
        _require_expected_json(rebuilt.to_data(), expected, "entry")
        return rebuilt
    except N3CorpusError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise N3ManifestError("corpus entry storage is malformed") from exc


def _cache_directory(cache_dir: object, *, create: bool) -> Path:
    raw = _path(cache_dir, "cache directory", N3CorpusError)
    try:
        resolved = raw.expanduser().resolve(strict=False)
        repository = REPOSITORY_ROOT.resolve(strict=True)
    except (OSError, RuntimeError) as exc:
        raise N3CorpusError("cache directory cannot be resolved") from exc
    if resolved == repository or repository in resolved.parents:
        raise N3CorpusError(
            "coefficient caches must be external to the repository"
        )
    if create:
        try:
            resolved.mkdir(parents=True, exist_ok=True)
        except OSError as exc:
            raise N3FetchError("external cache directory cannot be created") from exc
    if not resolved.exists():
        raise N3CacheMissingError("external cache directory does not exist")
    try:
        info = resolved.lstat()
    except OSError as exc:
        raise N3CacheCorruptError("external cache directory cannot be inspected") from exc
    if stat.S_ISLNK(info.st_mode) or not stat.S_ISDIR(info.st_mode):
        raise N3CacheCorruptError("external cache path is not a real directory")
    return resolved


def _validate_payload_identity(payload: object, entry: N3CorpusEntry) -> tuple[str, ...]:
    if type(payload) is not bytes:
        raise N3CacheCorruptError("scheme payload requires exact bytes storage")
    if len(payload) > MAX_DOWNLOAD_BYTES:
        raise N3CacheCorruptError("scheme payload exceeds the hard stream ceiling")
    if len(payload) != entry.content_length:
        raise N3CacheCorruptError("scheme payload has the wrong pinned byte length")
    if sha256(payload).hexdigest() != entry.sha256:
        raise N3CacheCorruptError("scheme payload SHA-256 does not match the manifest")
    if b"\r" in payload or not payload.endswith(b"\n"):
        raise N3CacheCorruptError("scheme payload must use LF and a final newline")
    try:
        text = payload.decode("ascii", errors="strict")
    except UnicodeDecodeError as exc:
        raise N3CacheCorruptError("scheme payload is not strict ASCII") from exc
    lines = text.split("\n")
    if not lines or lines[-1] != "":
        raise N3CacheCorruptError("scheme payload lacks its final empty split")
    lines = lines[:-1]
    if len(lines) != N3_TERM_COUNT or any(not line for line in lines):
        raise N3CacheCorruptError("scheme payload must have exactly 23 nonblank lines")
    if any(len(line.encode("ascii")) > MAX_LINE_BYTES for line in lines):
        raise N3CacheCorruptError("scheme expression line exceeds its hard byte cap")
    return tuple(lines)


def _cached_payload(entry: N3CorpusEntry, cache_dir: object) -> tuple[Path, bytes]:
    directory = _cache_directory(cache_dir, create=False)
    candidate = directory / entry.cache_filename
    payload = _read_regular_file(
        candidate,
        MAX_DOWNLOAD_BYTES,
        missing_error=N3CacheMissingError,
        corrupt_error=N3CacheCorruptError,
    )
    _validate_payload_identity(payload, entry)
    return candidate, payload


def resolve_cached_scheme(
    entry_id: object,
    cache_dir: object,
    *,
    manifest_path: object = DEFAULT_MANIFEST_PATH,
) -> Path:
    """Resolve a pinned cache object offline, distinguishing missing/corrupt."""

    manifest = load_n3_manifest(manifest_path)
    entry = manifest.entry(entry_id)
    path, _ = _cached_payload(entry, cache_dir)
    return path


_LINE_PATTERN = re.compile(r"\(([^()]*)\)\*\(([^()]*)\)\*\(([^()]*)\)")
_VARIABLE_PATTERN = re.compile(r"([abc])([1-3])([1-3])")


def _parse_linear_form(raw: str, expected_prefix: str) -> tuple[int, ...]:
    if type(raw) is not str or type(expected_prefix) is not str:
        raise N3CacheCorruptError("linear-form parser requires exact strings")
    if any(character.isspace() and character != " " for character in raw):
        raise N3CacheCorruptError("linear form contains forbidden whitespace")
    compact = raw.replace(" ", "")
    if not compact or len(compact) > MAX_LINE_BYTES:
        raise N3CacheCorruptError("linear form is empty or over its cap")
    values = [0] * 9
    seen: set[int] = set()
    position = 0
    while position < len(compact):
        sign_value = 1
        if compact[position] in "+-":
            sign_value = -1 if compact[position] == "-" else 1
            position += 1
        elif position != 0:
            raise N3CacheCorruptError("linear-form terms lack an explicit separator")
        match = _VARIABLE_PATTERN.match(compact, position)
        if match is None or match.group(1) != expected_prefix:
            raise N3CacheCorruptError("linear form has a malformed or wrong-color variable")
        position = match.end()
        row = int(match.group(2)) - 1
        column = int(match.group(3)) - 1
        index = row * 3 + column
        if index in seen:
            raise N3CacheCorruptError("linear form repeats a coordinate")
        seen.add(index)
        values[index] = sign_value
        if position < len(compact) and compact[position] not in "+-":
            raise N3CacheCorruptError("linear form contains an unparsed token")
    if not seen or any(value not in N3_COEFFICIENT_SET for value in values):
        raise N3CacheCorruptError("linear form violates the nonzero ternary locus")
    return tuple(values)


def _transpose_third_factor(values: tuple[int, ...]) -> tuple[int, ...]:
    if (type(values) is not tuple or len(values) != 9
            or any(type(value) is not int for value in values)):
        raise N3CacheCorruptError("third factor is not a canonical 3x3 coefficient vector")
    return tuple(values[column * 3 + row] for row in range(3) for column in range(3))


def _brent_failure_count(decomposition: Decomposition) -> int:
    expanded = decomposition.expand()
    target = N3_FORMAT.canonical_target_tensor(decomposition.space.ring)
    failures = 0
    for coordinate in product(range(9), repeat=3):
        if expanded.coefficient(coordinate) != target.coefficient(coordinate):
            failures += 1
    return failures


def _parse_verified_payload(
    payload: bytes,
    entry: N3CorpusEntry,
) -> Decomposition:
    lines = _validate_payload_identity(payload, entry)
    space = N3_FORMAT.tensor_space(Z)
    direct_terms = []
    internal_terms = []
    weight = 0
    for line in lines:
        match = _LINE_PATTERN.fullmatch(line)
        if match is None:
            raise N3CacheCorruptError("scheme line violates the closed JKU grammar")
        left = _parse_linear_form(match.group(1), "a")
        right = _parse_linear_form(match.group(2), "b")
        source_third = _parse_linear_form(match.group(3), "c")
        internal_third = _transpose_third_factor(source_third)
        support_sizes = tuple(
            sum(value != 0 for value in factor)
            for factor in (left, right, source_third)
        )
        term_weight = 1
        for support_size in support_sizes:
            term_weight *= support_size
        weight += term_weight
        try:
            direct_terms.append(RankOneTerm(space, (left, right, source_third)))
            internal_terms.append(RankOneTerm(space, (left, right, internal_third)))
        except (TypeError, ValueError, ExactArithmeticError) as exc:
            raise N3CacheCorruptError("scheme term reconstruction failed") from exc
    if weight != entry.expansion_weight:
        raise N3CacheCorruptError("scheme expansion weight differs from the pinned value")
    try:
        direct = Decomposition(space, tuple(direct_terms))
        internal = Decomposition(space, tuple(internal_terms))
        direct.require_nonzero_presentation()
        internal.require_nonzero_presentation()
    except (TypeError, ValueError, ExactArithmeticError) as exc:
        raise N3CacheCorruptError("scheme violates the nonzero rank-one locus") from exc
    if direct.slot_count != N3_TERM_COUNT or internal.slot_count != N3_TERM_COUNT:
        raise N3CacheCorruptError("scheme has the wrong exact rank")
    if _brent_failure_count(direct) != EXPECTED_UNTRANSPOSED_BRENT_FAILURES:
        raise N3CacheCorruptError("source trace convention no longer has 36 direct failures")
    if _brent_failure_count(internal) != 0:
        raise N3CacheCorruptError("transposed scheme fails an exact Brent coefficient")
    return internal


def parse_jku_exp(payload: object, entry: object) -> Decomposition:
    """Parse one pinned payload and verify its complete integral Brent table."""

    canonical_entry = _canonical_entry(entry)
    if type(payload) is not bytes:
        raise N3CacheCorruptError("JKU parser requires exact bytes")
    return _parse_verified_payload(payload, canonical_entry)


def _canonical_ring(value: object, *, allow_z: bool) -> BaseRing:
    if type(value) is not BaseRing:
        raise N3CorpusError("base change requires exact BaseRing storage")
    try:
        kind = value.kind
        modulus = value.modulus
    except AttributeError as exc:
        raise N3CorpusError("base-ring fields are missing") from exc
    legal = {"Q", "GF", "Z"} if allow_z else {"Q", "GF"}
    if (type(kind) is not str or kind not in legal
            or modulus is not None and type(modulus) is not int):
        raise N3CorpusError("base-change ring is outside its exact domain")
    try:
        return BaseRing(kind, modulus)
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise N3CorpusError("base-change ring is malformed") from exc


def _ring_key(ring: BaseRing) -> tuple[str, int | None]:
    return ring.kind, ring.modulus


def _space_key(space: object) -> tuple[object, ...]:
    if (type(space) is not TensorSpace
            or type(space.ring) is not BaseRing
            or type(space.factors) is not tuple
            or type(space.name) is not str):
        raise N3CorpusError("N3 tensor-space storage is noncanonical")
    ring = _canonical_ring(space.ring, allow_z=True)
    factors = []
    for factor in space.factors:
        if (type(factor) is not FactorSpace
                or type(factor.name) is not str
                or type(factor.basis) is not tuple
                or any(type(label) is not str for label in factor.basis)):
            raise N3CorpusError("N3 factor-space storage is noncanonical")
        factors.append((factor.name, factor.basis))
    return _ring_key(ring), tuple(factors), space.name


def _canonical_scalar(value: object, ring: BaseRing) -> Scalar:
    expected_type = Fraction if ring.kind == "Q" else int
    if type(value) is not expected_type:
        raise N3CorpusError("N3 decomposition uses noncanonical scalar storage")
    try:
        canonical = ring.coerce(value)  # type: ignore[arg-type]
    except (ExactArithmeticError, TypeError, ValueError, AttributeError) as exc:
        raise N3CorpusError("N3 decomposition has a malformed scalar") from exc
    if canonical != value:
        raise N3CorpusError("N3 scalar changes under canonical coercion")
    return canonical


def _canonical_decomposition(
    value: object,
    ring: BaseRing,
) -> Decomposition:
    if (type(value) is not Decomposition
            or type(value.space) is not TensorSpace
            or type(value.terms) is not tuple
            or len(value.terms) != N3_TERM_COUNT):
        raise N3CorpusError("N3 decomposition outer storage is malformed")
    expected_space = N3_FORMAT.tensor_space(ring)
    if _space_key(value.space) != _space_key(expected_space):
        raise N3CorpusError("N3 decomposition has the wrong canonical ambient space")
    terms = []
    for term in value.terms:
        if (type(term) is not RankOneTerm
                or type(term.space) is not TensorSpace
                or _space_key(term.space) != _space_key(expected_space)
                or type(term.factors) is not tuple
                or len(term.factors) != 3):
            raise N3CorpusError("N3 term storage is malformed")
        factors = []
        for factor in term.factors:
            if type(factor) is not tuple or len(factor) != 9:
                raise N3CorpusError("N3 factor storage is malformed")
            factors.append(tuple(_canonical_scalar(scalar, ring) for scalar in factor))
        terms.append(RankOneTerm(expected_space, tuple(factors)))
    try:
        rebuilt = Decomposition(expected_space, tuple(terms))
        rebuilt.require_nonzero_presentation()
        return rebuilt
    except (TypeError, ValueError, ExactArithmeticError) as exc:
        raise N3CorpusError("N3 decomposition reconstruction failed") from exc


def _decomposition_key(value: Decomposition) -> tuple[object, ...]:
    return _space_key(value.space), tuple(term.factors for term in value.terms)


def _expansion_weight(value: Decomposition) -> int:
    weight = 0
    ring = value.space.ring
    for term in value.terms:
        term_weight = 1
        for factor in term.factors:
            term_weight *= sum(not ring.is_zero(scalar) for scalar in factor)
        weight += term_weight
    return weight


def _analysis_context(
    ring: BaseRing,
    *,
    relation_kind: str,
    coefficient_locus: str,
) -> AnalysisContext:
    canonical = _canonical_ring(ring, allow_z=True)
    try:
        return AnalysisContext(
            base_ring=canonical.label,
            characteristic=canonical.characteristic,
            rank_kind="exact rank-23 tensor presentation",
            matrix_format=N3_MATRIX_FORMAT_LABEL,
            coefficient_locus=coefficient_locus,
            support_locus="unrestricted coordinate support",
            term_locus="nonzero rank-one terms",
            equivalence_group="none; fixed pinned JKU source coordinates",
            relation_kind=relation_kind,
        )
    except (TypeError, ValueError, AttributeError) as exc:
        raise N3CorpusError("N3 analysis context is malformed") from exc


@dataclass(frozen=True)
class N3Provenance:
    corpus_id: str
    entry_id: str
    source_url: str
    metadata_url: str
    retrieved_on: str
    sha256: str
    content_length: int
    etag: str
    last_modified: str
    cache_object: str
    source_ring: str
    format_id: str
    source_trace_identity: str
    third_factor_transform: str
    term_count: int
    expansion_weight: int
    brent_equation_count: int
    direct_untransposed_failure_count: int
    license_status: str
    redistribution_permission: str
    local_fixture: None
    brent_verified: bool

    def __post_init__(self) -> None:
        text_fields = (
            self.corpus_id, self.entry_id, self.source_url, self.metadata_url,
            self.retrieved_on, self.sha256, self.etag, self.last_modified,
            self.cache_object, self.source_ring, self.format_id,
            self.source_trace_identity, self.third_factor_transform,
            self.license_status, self.redistribution_permission,
        )
        if any(type(value) is not str or not value.strip() for value in text_fields):
            raise N3CorpusError("N3 provenance text storage is malformed")
        integer_fields = (
            self.content_length, self.term_count, self.expansion_weight,
            self.brent_equation_count, self.direct_untransposed_failure_count,
        )
        if (any(type(value) is not int or value < 0 for value in integer_fields)
                or self.local_fixture is not None
                or type(self.brent_verified) is not bool
                or self.brent_verified is not True):
            raise N3CorpusError("N3 provenance scalar storage is malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "corpus_id": self.corpus_id,
            "entry_id": self.entry_id,
            "source_url": self.source_url,
            "metadata_url": self.metadata_url,
            "retrieved_on": self.retrieved_on,
            "sha256": self.sha256,
            "content_length": self.content_length,
            "etag": self.etag,
            "last_modified": self.last_modified,
            "cache_object": self.cache_object,
            "source_ring": self.source_ring,
            "format_id": self.format_id,
            "source_trace_identity": self.source_trace_identity,
            "third_factor_transform": self.third_factor_transform,
            "term_count": self.term_count,
            "expansion_weight": self.expansion_weight,
            "brent_equation_count": self.brent_equation_count,
            "direct_untransposed_failure_count": (
                self.direct_untransposed_failure_count
            ),
            "license_status": self.license_status,
            "redistribution_permission": self.redistribution_permission,
            "local_fixture": None,
            "brent_verified": self.brent_verified,
        }


def _provenance_for(entry: N3CorpusEntry) -> N3Provenance:
    return N3Provenance(
        CORPUS_ID,
        entry.entry_id,
        entry.source_url,
        entry.metadata_url,
        entry.retrieved_on,
        entry.sha256,
        entry.content_length,
        entry.etag,
        entry.last_modified,
        f"sha256:{entry.sha256}",
        "Z",
        N3_FORMAT_ID,
        N3_SOURCE_TRACE_IDENTITY,
        N3_THIRD_FACTOR_TRANSFORM,
        N3_TERM_COUNT,
        entry.expansion_weight,
        N3_BRENT_EQUATION_COUNT,
        EXPECTED_UNTRANSPOSED_BRENT_FAILURES,
        entry.license_status,
        entry.redistribution_permission,
        None,
        True,
    )


def _provenance_key(value: N3Provenance) -> tuple[object, ...]:
    data = value.to_data()
    return tuple((key, data[key]) for key in data)


@dataclass(frozen=True)
class ImportedN3Scheme:
    entry: N3CorpusEntry
    decomposition: Decomposition
    matrix_format: MatrixFormat
    provenance: N3Provenance

    def __post_init__(self) -> None:
        entry = _canonical_entry(self.entry)
        if (type(self.matrix_format) is not MatrixFormat
                or type(self.matrix_format.m) is not int
                or type(self.matrix_format.n) is not int
                or type(self.matrix_format.p) is not int
                or (self.matrix_format.m, self.matrix_format.n, self.matrix_format.p)
                != (3, 3, 3)
                or type(self.provenance) is not N3Provenance):
            raise N3CorpusError("imported N3 scheme outer storage is malformed")
        decomposition = _canonical_decomposition(self.decomposition, Z)
        expected_provenance = _provenance_for(entry)
        if (_provenance_key(self.provenance) != _provenance_key(expected_provenance)
                or _brent_failure_count(decomposition) != 0
                or _expansion_weight(decomposition) != entry.expansion_weight):
            raise N3CorpusError("imported N3 scheme failed provenance or Brent verification")
        object.__setattr__(self, "entry", entry)
        object.__setattr__(self, "decomposition", decomposition)
        object.__setattr__(self, "matrix_format", N3_FORMAT)
        object.__setattr__(self, "provenance", expected_provenance)

    @property
    def field(self) -> BaseRing:
        return Z

    @property
    def integral_parent(self) -> "ImportedN3Scheme":
        return self

    def to_data(self) -> dict[str, object]:
        scheme = _canonical_imported(self)
        return {
            "kind": "verified_pinned_integral_n3_scheme",
            "entry_id": scheme.entry.entry_id,
            "matrix_format": N3_FORMAT.to_json(),
            "field": "Z",
            "term_count": N3_TERM_COUNT,
            "expansion_weight": scheme.entry.expansion_weight,
            "all_729_brent_equations_verified": True,
            "integral_parent_verified": True,
            "analysis_context": _analysis_context(
                Z,
                coefficient_locus="integral coefficients in {-1,0,1} from pinned JKU bytes",
                relation_kind=(
                    "exact equality to <3,3,3> after mandatory source third-factor transpose"
                ),
            ).to_json(),
            "provenance": scheme.provenance.to_data(),
        }


def _canonical_imported(value: object) -> ImportedN3Scheme:
    if type(value) is not ImportedN3Scheme:
        raise N3CorpusError("integral scheme requires the exact imported record type")
    try:
        return ImportedN3Scheme(
            value.entry, value.decomposition, value.matrix_format, value.provenance
        )
    except N3CorpusError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise N3CorpusError("imported N3 scheme storage is malformed") from exc


def import_cached_scheme(
    entry_id: object,
    cache_dir: object,
    *,
    manifest_path: object = DEFAULT_MANIFEST_PATH,
) -> ImportedN3Scheme:
    """Import and fully verify a cached scheme without any network access."""

    manifest = load_n3_manifest(manifest_path)
    entry = manifest.entry(entry_id)
    _, payload = _cached_payload(entry, cache_dir)
    try:
        decomposition = parse_jku_exp(payload, entry)
        return ImportedN3Scheme(entry, decomposition, N3_FORMAT, _provenance_for(entry))
    except N3CacheCorruptError:
        raise
    except N3CorpusError as exc:
        raise N3CacheCorruptError("cached scheme verification failed") from exc


@dataclass(frozen=True)
class IntegralParentProof:
    entry_id: str
    parent_sha256: str
    parent_ring: str
    target_ring: str
    map_kind: str
    parent_brent_verified: bool
    target_brent_verified: bool
    characteristic_zero_lift_authorized: bool

    def __post_init__(self) -> None:
        for value in (
            self.entry_id, self.parent_sha256, self.parent_ring,
            self.target_ring, self.map_kind,
        ):
            if type(value) is not str or not value.strip():
                raise N3CorpusError("integral-parent proof text storage is malformed")
        if (type(self.parent_brent_verified) is not bool
                or self.parent_brent_verified is not True
                or type(self.target_brent_verified) is not bool
                or self.target_brent_verified is not True
                or type(self.characteristic_zero_lift_authorized) is not bool):
            raise N3CorpusError("integral-parent proof truth storage is malformed")

    def to_data(self) -> dict[str, object]:
        return {
            "entry_id": self.entry_id,
            "parent_sha256": self.parent_sha256,
            "parent_ring": self.parent_ring,
            "target_ring": self.target_ring,
            "map_kind": self.map_kind,
            "parent_brent_verified": self.parent_brent_verified,
            "target_brent_verified": self.target_brent_verified,
            "characteristic_zero_lift_authorized": (
                self.characteristic_zero_lift_authorized
            ),
        }


def _proof_for(parent: ImportedN3Scheme, target: BaseRing) -> IntegralParentProof:
    if target.kind == "Q":
        map_kind = "canonical_inclusion_Z_to_Q"
        lift_allowed = True
    elif target.kind == "GF":
        map_kind = f"canonical_reduction_Z_to_GF({target.modulus})"
        lift_allowed = False
    else:
        raise N3CorpusError("base-change target must be Q or GF(p)")
    return IntegralParentProof(
        parent.entry.entry_id,
        parent.entry.sha256,
        "Z",
        target.label,
        map_kind,
        True,
        True,
        lift_allowed,
    )


def _proof_key(value: IntegralParentProof) -> tuple[object, ...]:
    data = value.to_data()
    return tuple((key, data[key]) for key in data)


@dataclass(frozen=True)
class BaseChangedN3Scheme:
    entry: N3CorpusEntry
    decomposition: Decomposition
    matrix_format: MatrixFormat
    provenance: N3Provenance
    integral_parent: ImportedN3Scheme
    field: BaseRing
    proof: IntegralParentProof

    def __post_init__(self) -> None:
        parent = _canonical_imported(self.integral_parent)
        entry = _canonical_entry(self.entry)
        target = _canonical_ring(self.field, allow_z=False)
        if (type(self.matrix_format) is not MatrixFormat
                or (self.matrix_format.m, self.matrix_format.n, self.matrix_format.p)
                != (3, 3, 3)
                or type(self.provenance) is not N3Provenance
                or type(self.proof) is not IntegralParentProof):
            raise N3CorpusError("base-changed N3 scheme outer storage is malformed")
        decomposition = _canonical_decomposition(self.decomposition, target)
        try:
            expected = parent.decomposition.base_change(target)
        except (TypeError, ValueError, ExactArithmeticError) as exc:
            raise N3CorpusError("integral-parent base change failed") from exc
        if (_decomposition_key(decomposition) != _decomposition_key(expected)
                or entry.entry_id != parent.entry.entry_id
                or _provenance_key(self.provenance)
                != _provenance_key(parent.provenance)
                or _proof_key(self.proof) != _proof_key(_proof_for(parent, target))
                or _brent_failure_count(decomposition) != 0):
            raise N3CorpusError("base-changed N3 scheme lacks its exact integral parent proof")
        object.__setattr__(self, "entry", parent.entry)
        object.__setattr__(self, "decomposition", decomposition)
        object.__setattr__(self, "matrix_format", N3_FORMAT)
        object.__setattr__(self, "provenance", parent.provenance)
        object.__setattr__(self, "integral_parent", parent)
        object.__setattr__(self, "field", target)
        object.__setattr__(self, "proof", _proof_for(parent, target))

    def to_data(self) -> dict[str, object]:
        scheme = _canonical_base_changed(self)
        return {
            "kind": "verified_integral_parent_base_change_n3_scheme",
            "entry_id": scheme.entry.entry_id,
            "matrix_format": N3_FORMAT.to_json(),
            "field": scheme.field.label,
            "term_count": N3_TERM_COUNT,
            "all_729_brent_equations_verified": True,
            "analysis_context": _analysis_context(
                scheme.field,
                coefficient_locus=(
                    f"canonical base change from pinned integral parent to {scheme.field.label}"
                ),
                relation_kind=scheme.proof.map_kind,
            ).to_json(),
            "integral_parent_proof": scheme.proof.to_data(),
            "provenance": scheme.provenance.to_data(),
        }


def _canonical_base_changed(value: object) -> BaseChangedN3Scheme:
    if type(value) is not BaseChangedN3Scheme:
        raise N3CorpusError("base-changed scheme requires its exact record type")
    try:
        return BaseChangedN3Scheme(
            value.entry,
            value.decomposition,
            value.matrix_format,
            value.provenance,
            value.integral_parent,
            value.field,
            value.proof,
        )
    except N3CorpusError:
        raise
    except (TypeError, ValueError, AttributeError) as exc:
        raise N3CorpusError("base-changed N3 scheme storage is malformed") from exc


def base_change_scheme(
    scheme: object,
    target_ring: object,
) -> BaseChangedN3Scheme:
    """Base-change only from a fully verified integral parent.

    A finite-field object is never accepted as a characteristic-zero lift.
    ``Q`` receives the canonical inclusion from the stored integral parent;
    ``GF(p)`` receives canonical coefficientwise reduction and retains the same
    parent proof.
    """

    parent = _canonical_imported(scheme)
    target = _canonical_ring(target_ring, allow_z=False)
    try:
        decomposition = parent.decomposition.base_change(target)
    except (TypeError, ValueError, ExactArithmeticError) as exc:
        raise N3CorpusError("integral-parent base change failed") from exc
    return BaseChangedN3Scheme(
        parent.entry,
        decomposition,
        N3_FORMAT,
        parent.provenance,
        parent,
        target,
        _proof_for(parent, target),
    )


class _RejectRedirects(HTTPRedirectHandler):
    def redirect_request(self, req, fp, code, msg, headers, newurl):  # type: ignore[no-untyped-def]
        return None


def _response_header(headers: object, name: str) -> str | None:
    try:
        value = headers.get(name)  # type: ignore[union-attr]
    except (TypeError, ValueError, AttributeError) as exc:
        raise N3FetchError("response headers are malformed") from exc
    if value is None:
        return None
    if type(value) is not str:
        raise N3FetchError(f"response header {name} is not an exact string")
    return value


def _open_explicit(request: Request, opener: object) -> object:
    try:
        if opener is None:
            return build_opener(_RejectRedirects()).open(request, timeout=30)
        if callable(opener):
            return opener(request)
        method = opener.open  # type: ignore[union-attr]
        if not callable(method):
            raise N3FetchError("fetch opener has no callable open method")
        return method(request)
    except N3FetchError:
        raise
    except (HTTPError, URLError, OSError, TypeError, ValueError, AttributeError) as exc:
        raise N3FetchError("explicit pinned fetch failed") from exc


def _read_response(response: object, entry: N3CorpusEntry) -> bytes:
    try:
        status_value = response.status  # type: ignore[union-attr]
        if status_value is None:
            status_value = response.getcode()  # type: ignore[union-attr]
        final_url = response.geturl()  # type: ignore[union-attr]
        headers = response.headers  # type: ignore[union-attr]
    except (TypeError, ValueError, AttributeError) as exc:
        raise N3FetchError("response metadata are malformed") from exc
    if type(status_value) is not int or status_value != 200:
        raise N3FetchError("pinned fetch requires exact HTTP status 200")
    if type(final_url) is not str or final_url != entry.source_url:
        raise N3FetchError("pinned fetch redirected or changed its exact URL")
    if _response_header(headers, "ETag") != entry.etag:
        raise N3FetchError("response ETag differs from the pinned value")
    if _response_header(headers, "Last-Modified") != entry.last_modified:
        raise N3FetchError("response Last-Modified differs from the pinned value")
    length = _response_header(headers, "Content-Length")
    if type(length) is not str or not length.isascii() or not length.isdigit() \
            or int(length) != entry.content_length:
        raise N3FetchError("response Content-Length differs from the pinned value")
    encoding = _response_header(headers, "Content-Encoding")
    if encoding not in (None, "identity"):
        raise N3FetchError("response uses a non-identity content encoding")
    chunks = []
    total = 0
    try:
        while True:
            requested = min(1024, MAX_DOWNLOAD_BYTES + 1 - total)
            chunk = response.read(requested)  # type: ignore[union-attr]
            if type(chunk) is not bytes:
                raise N3FetchError("response stream returned non-bytes data")
            if len(chunk) > requested:
                raise N3FetchError("response stream exceeded the requested chunk bound")
            if not chunk:
                break
            chunks.append(chunk)
            total += len(chunk)
            if total > MAX_DOWNLOAD_BYTES:
                raise N3FetchError("response stream exceeds the hard byte ceiling")
    except N3FetchError:
        raise
    except (OSError, TypeError, ValueError, AttributeError) as exc:
        raise N3FetchError("response stream read failed") from exc
    payload = b"".join(chunks)
    try:
        _validate_payload_identity(payload, entry)
        _parse_verified_payload(payload, entry)
    except N3CacheCorruptError as exc:
        raise N3FetchError("fetched payload failed pinned verification") from exc
    return payload


def _atomic_install(directory: Path, entry: N3CorpusEntry, payload: bytes) -> Path:
    candidate = directory / entry.cache_filename
    descriptor = -1
    temporary_name: str | None = None
    try:
        descriptor, temporary_name = tempfile.mkstemp(
            prefix=f".{entry.entry_id}.", suffix=".tmp", dir=directory
        )
        offset = 0
        while offset < len(payload):
            written = os.write(descriptor, payload[offset:])
            if type(written) is not int or written <= 0:
                raise N3FetchError("atomic cache write made no progress")
            offset += written
        os.fsync(descriptor)
        os.close(descriptor)
        descriptor = -1
        os.replace(temporary_name, candidate)
        temporary_name = None
        return candidate
    except N3FetchError:
        raise
    except OSError as exc:
        raise N3FetchError("atomic external cache install failed") from exc
    finally:
        if descriptor >= 0:
            os.close(descriptor)
        if temporary_name is not None:
            try:
                os.unlink(temporary_name)
            except FileNotFoundError:
                pass
            except OSError:
                pass


def _fetch_entry(
    entry: N3CorpusEntry,
    directory: Path,
    opener: object,
) -> Path:
    request = Request(
        entry.source_url,
        headers={"Accept-Encoding": "identity", "User-Agent": "n3-corpus-verifier/1"},
        method="GET",
    )
    response = _open_explicit(request, opener)
    try:
        payload = _read_response(response, entry)
    finally:
        try:
            close = response.close  # type: ignore[union-attr]
            if callable(close):
                close()
        except (TypeError, ValueError, AttributeError, OSError):
            pass
    return _atomic_install(directory, entry, payload)


def fetch_scheme(
    entry_id: object,
    cache_dir: object,
    *,
    manifest_path: object = DEFAULT_MANIFEST_PATH,
    opener: object = None,
) -> Path:
    """Explicitly fetch, verify, and atomically install one pinned object."""

    manifest = load_n3_manifest(manifest_path)
    entry = manifest.entry(entry_id)
    directory = _cache_directory(cache_dir, create=True)
    return _fetch_entry(entry, directory, opener)


def _entry_id_sequence(entry_ids: object) -> tuple[str, ...]:
    if entry_ids is None:
        return CANONICAL_ENTRY_ORDER
    if isinstance(entry_ids, (str, bytes, bytearray, MappingABC)):
        raise N3FetchError("entry IDs require a bounded nontext iterable")
    try:
        raw = tuple(islice(iter(entry_ids), len(CANONICAL_ENTRY_ORDER) + 1))  # type: ignore[arg-type]
    except Exception as exc:
        raise N3FetchError("entry IDs are not a finite iterable") from exc
    if (not raw or len(raw) > len(CANONICAL_ENTRY_ORDER)
            or any(type(value) is not str or value not in CANONICAL_ENTRY_ORDER
                   for value in raw)
            or len(set(raw)) != len(raw)):
        raise N3FetchError("entry IDs are duplicate, unknown, empty, or over cap")
    return raw


def fetch_corpus(
    cache_dir: object,
    *,
    entry_ids: object = None,
    manifest_path: object = DEFAULT_MANIFEST_PATH,
    opener: object = None,
) -> tuple[Path, ...]:
    """Explicitly fetch a preregistered subset after preflighting every ID."""

    manifest = load_n3_manifest(manifest_path)
    selected = _entry_id_sequence(entry_ids)
    entries = tuple(manifest.entry(entry_id) for entry_id in selected)
    directory = _cache_directory(cache_dir, create=True)
    return tuple(_fetch_entry(entry, directory, opener) for entry in entries)


__all__ = [
    "BaseChangedN3Scheme", "CANONICAL_ENTRY_ORDER", "CORPUS_ID",
    "DEFAULT_MANIFEST_PATH", "EXPECTED_UNTRANSPOSED_BRENT_FAILURES",
    "ImportedN3Scheme", "IntegralParentProof", "MAX_DOWNLOAD_BYTES",
    "MAX_LINE_BYTES", "N3CacheCorruptError", "N3CacheMissingError",
    "N3CachePolicy", "N3Catalogue", "N3Citation", "N3CorpusEntry",
    "N3CorpusError", "N3CorpusManifest", "N3FetchError",
    "N3FormatContract", "N3ManifestError", "N3Provenance",
    "N3_BRENT_EQUATION_COUNT", "N3_COEFFICIENT_SET", "N3_FACTOR_DIMENSIONS",
    "N3_FORMAT", "N3_FORMAT_ID", "N3_INTERNAL_TARGET_IDENTITY",
    "N3_MATRIX_FORMAT_LABEL", "N3_SOURCE_TRACE_IDENTITY", "N3_TERM_COUNT",
    "N3_THIRD_FACTOR_TRANSFORM", "base_change_scheme", "fetch_corpus",
    "fetch_scheme", "import_cached_scheme", "load_n3_manifest",
    "parse_jku_exp", "resolve_cached_scheme", "validate_n3_manifest",
]
