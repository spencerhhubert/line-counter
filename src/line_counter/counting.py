from __future__ import annotations

from pathlib import Path

from line_counter.config import (
    DOCS_EXCLUDED_DIR_NAMES,
    DOCS_EXTENSIONS,
    DOCS_ROOT,
    EXCLUDED_DIR_NAMES,
    EXCLUDED_FILE_NAMES,
    EXCLUDED_PATHS,
    KICAD_ROOT,
    KICAD_SOURCE_EXTENSIONS,
    LANGUAGE_NAMES,
    SOURCE_AREAS,
    SOURCE_EXTENSIONS,
    SPECIAL_FILE_LANGUAGES,
    SPECIAL_FILE_NAMES,
)
from line_counter.models import AreaReport, CurrentReport, DocsReport, KiCadReport


def countTextLines(path: Path) -> int:
    with path.open("r", encoding="utf-8", errors="ignore") as file_handle:
        return sum(1 for _ in file_handle)


def countWords(path: Path) -> int:
    with path.open("r", encoding="utf-8", errors="ignore") as file_handle:
        return sum(len(line.split()) for line in file_handle)


def isExcludedPath(path: Path) -> bool:
    if any(part in EXCLUDED_DIR_NAMES for part in path.parts):
        return True
    return any(excluded_path == path or excluded_path in path.parents for excluded_path in EXCLUDED_PATHS)


def shouldCountSourceFile(path: Path) -> bool:
    if path.name in EXCLUDED_FILE_NAMES:
        return False
    if isExcludedPath(path.parent):
        return False
    if path.name in SPECIAL_FILE_NAMES:
        return True
    return path.suffix in SOURCE_EXTENSIONS


def detectLanguage(path: Path) -> str:
    if path.name in SPECIAL_FILE_LANGUAGES:
        return SPECIAL_FILE_LANGUAGES[path.name]
    return LANGUAGE_NAMES.get(path.suffix, path.suffix.lstrip(".") or "other")


def collectSorterSubAreas(repo_root: Path) -> list[tuple[str, Path]]:
    sorter_root = repo_root / "software/sorter"
    fixed_paths = [
        ("sorter/backend", Path("software/sorter/backend")),
        ("sorter/frontend", Path("software/sorter/frontend")),
        ("sorter/scripts", Path("software/sorter/scripts")),
    ]
    seen_paths = {path for _, path in fixed_paths}
    extra_paths: list[tuple[str, Path]] = []
    for child_path in sorted(sorter_root.iterdir()):
        if not child_path.is_dir():
            continue
        relative_path = child_path.relative_to(repo_root)
        if relative_path in seen_paths:
            continue
        if isExcludedPath(relative_path):
            continue
        extra_paths.append((f"sorter/{child_path.name}", relative_path))
    return fixed_paths + extra_paths


def collectAreaReport(repo_root: Path, name: str, area_root: Path) -> AreaReport:
    files = 0
    lines = 0
    bytes_total = 0
    language_totals: dict[str, int] = {}
    for path in sorted((repo_root / area_root).rglob("*")):
        if not path.is_file():
            continue
        relative_path = path.relative_to(repo_root)
        if not shouldCountSourceFile(relative_path):
            continue
        file_lines = countTextLines(path)
        language_name = detectLanguage(relative_path)
        files += 1
        lines += file_lines
        bytes_total += path.stat().st_size
        language_totals[language_name] = language_totals.get(language_name, 0) + file_lines
    return AreaReport(
        name=name,
        path=str(area_root),
        files=files,
        lines=lines,
        bytes=bytes_total,
        language_counts=sorted(language_totals.items(), key=lambda item: (-item[1], item[0])),
    )


def shouldCountDocsFile(path: Path) -> bool:
    if any(part in DOCS_EXCLUDED_DIR_NAMES for part in path.parts):
        return False
    return path.suffix in DOCS_EXTENSIONS


def collectDocsReport(repo_root: Path) -> DocsReport:
    files = 0
    lines = 0
    words = 0
    bytes_total = 0
    for path in sorted((repo_root / DOCS_ROOT).rglob("*")):
        if not path.is_file():
            continue
        relative_path = path.relative_to(repo_root)
        if not shouldCountDocsFile(relative_path):
            continue
        files += 1
        lines += countTextLines(path)
        words += countWords(path)
        bytes_total += path.stat().st_size
    return DocsReport(files=files, lines=lines, words=words, bytes=bytes_total)


def collectKiCadReport(repo_root: Path) -> KiCadReport:
    project_files = 0
    source_lines = 0
    total_files = 0
    total_bytes = 0
    extension_counts: dict[str, int] = {}
    for path in sorted((repo_root / KICAD_ROOT).rglob("*")):
        if not path.is_file():
            continue
        total_files += 1
        total_bytes += path.stat().st_size
        extension = path.suffix or "[no extension]"
        extension_counts[extension] = extension_counts.get(extension, 0) + 1
        if path.suffix not in KICAD_SOURCE_EXTENSIONS:
            continue
        project_files += 1
        source_lines += countTextLines(path)
    ranked_extensions = sorted(extension_counts.items(), key=lambda item: (-item[1], item[0]))[:8]
    return KiCadReport(
        project_files=project_files,
        source_lines=source_lines,
        total_files=total_files,
        total_bytes=total_bytes,
        extension_counts=ranked_extensions,
    )


def collectOverallLanguageCounts(areas: list[AreaReport]) -> list[tuple[str, int]]:
    language_totals: dict[str, int] = {}
    for area in areas:
        for language_name, line_count in area.language_counts:
            language_totals[language_name] = language_totals.get(language_name, 0) + line_count
    return sorted(language_totals.items(), key=lambda item: (-item[1], item[0]))


def buildCurrentReport(repo_root: Path) -> CurrentReport:
    dynamic_source_areas = collectSorterSubAreas(repo_root) + SOURCE_AREAS[3:]
    areas = [collectAreaReport(repo_root, name, root) for name, root in dynamic_source_areas]
    overall_language_counts = collectOverallLanguageCounts(areas)
    total_source_lines = sum(area.lines for area in areas)
    total_source_files = sum(area.files for area in areas)
    return CurrentReport(
        areas=areas,
        docs=collectDocsReport(repo_root),
        kicad=collectKiCadReport(repo_root),
        overall_language_counts=overall_language_counts,
        total_source_lines=total_source_lines,
        total_source_files=total_source_files,
    )
