from __future__ import annotations

from dataclasses import dataclass


@dataclass(frozen=True)
class AreaReport:
    name: str
    path: str
    files: int
    lines: int
    bytes: int
    language_counts: list[tuple[str, int]]


@dataclass(frozen=True)
class DocsReport:
    files: int
    lines: int
    words: int
    bytes: int


@dataclass(frozen=True)
class KiCadReport:
    project_files: int
    source_lines: int
    total_files: int
    total_bytes: int
    extension_counts: list[tuple[str, int]]


@dataclass(frozen=True)
class CurrentReport:
    areas: list[AreaReport]
    docs: DocsReport
    kicad: KiCadReport
    overall_language_counts: list[tuple[str, int]]
    total_source_lines: int
    total_source_files: int


@dataclass(frozen=True)
class HistoryPoint:
    date: str
    delta: int
    total_lines: int
    top_area_lines: dict[str, int]
    top_language_lines: dict[str, int]
    contributor_lines: dict[str, int]


@dataclass(frozen=True)
class HistoryReport:
    points: list[HistoryPoint]
    contributor_totals: list[tuple[str, int]]
