from __future__ import annotations

import subprocess
from datetime import datetime
from pathlib import Path

from line_counter.counting import detectLanguage, isExcludedPath, shouldCountSourceFile
from line_counter.models import HistoryPoint, HistoryReport

MAX_SPIKES = 8
MIN_SPIKE_DELTA = 500
def runGit(repo_root: Path, args: list[str]) -> str:
    command = ["git", "-C", str(repo_root), *args]
    result = subprocess.run(command, check=True, capture_output=True, text=True)
    return result.stdout


def detectArea(path: Path) -> str | None:
    path_str = str(path)
    if path_str.startswith("software/sorter/backend"):
        return "sorter/backend"
    if path_str.startswith("software/sorter/frontend"):
        return "sorter/frontend"
    if path_str.startswith("software/sorter/scripts"):
        return "sorter/scripts"
    if path_str.startswith("software/hive"):
        return "hive"
    if path_str.startswith("software/sorteros"):
        return "sorteros"
    if path_str.startswith("software/training"):
        return "training"
    if path_str.startswith("software/firmware/sorter_interface_firmware"):
        return "firmware"
    return None


def parseCommitList(raw_log: str) -> list[tuple[str, int, str]]:
    commits: list[tuple[str, int, str]] = []
    for line in raw_log.splitlines():
        if not line.strip():
            continue
        commit_sha, unix_ts, author = line.split("\t", 2)
        commits.append((commit_sha, int(unix_ts), author))
    return commits


def countCommitDelta(repo_root: Path, commit_sha: str) -> tuple[int, dict[str, int], dict[str, int]]:
    area_totals: dict[str, int] = {}
    language_totals: dict[str, int] = {}
    contributor_delta = 0
    raw_numstat = runGit(repo_root, ["show", "--numstat", "--format=", "--no-renames", commit_sha])
    for line in raw_numstat.splitlines():
        if not line.strip():
            continue
        fields = line.split("\t")
        if len(fields) < 3:
            continue
        added_raw, deleted_raw, path_raw = fields[0], fields[1], fields[2]
        if added_raw == "-" or deleted_raw == "-":
            continue
        relative_path = Path(path_raw)
        if isExcludedPath(relative_path.parent):
            continue
        if not shouldCountSourceFile(relative_path):
            continue
        area_name = detectArea(relative_path)
        if area_name is None:
            continue
        language_name = detectLanguage(relative_path)
        added = int(added_raw)
        deleted = int(deleted_raw)
        delta = added - deleted
        contributor_delta += delta
        area_totals[area_name] = area_totals.get(area_name, 0) + delta
        language_totals[language_name] = language_totals.get(language_name, 0) + delta
    return contributor_delta, area_totals, language_totals


def buildHistoryReport(repo_root: Path, branch: str) -> HistoryReport:
    raw_commit_log = runGit(
        repo_root,
        ["log", "--first-parent", "--reverse", "--format=%H%x09%ct%x09%an <%ae>", branch],
    )
    commits = parseCommitList(raw_commit_log)
    area_totals: dict[str, int] = {}
    language_totals: dict[str, int] = {}
    contributor_totals: dict[str, int] = {}
    overall_total = 0
    points: list[HistoryPoint] = []
    for commit_sha, unix_ts, contributor in commits:
        contributor_delta, area_delta, language_delta = countCommitDelta(repo_root, commit_sha)
        overall_total += contributor_delta
        for area_name, delta in area_delta.items():
            area_totals[area_name] = area_totals.get(area_name, 0) + delta
        for language_name, delta in language_delta.items():
            language_totals[language_name] = language_totals.get(language_name, 0) + delta
        contributor_totals[contributor] = contributor_totals.get(contributor, 0) + contributor_delta
        top_area_lines = dict(sorted(area_totals.items(), key=lambda item: item[1], reverse=True)[:6])
        top_language_lines = dict(sorted(language_totals.items(), key=lambda item: item[1], reverse=True)[:6])
        top_contributor_lines = dict(sorted(contributor_totals.items(), key=lambda item: item[1], reverse=True)[:8])
        points.append(
            HistoryPoint(
                date=datetime.utcfromtimestamp(unix_ts).strftime("%Y-%m-%d"),
                delta=contributor_delta,
                total_lines=max(0, overall_total),
                top_area_lines=top_area_lines,
                top_language_lines=top_language_lines,
                contributor_lines=top_contributor_lines,
            )
        )
    contributor_rank = sorted(contributor_totals.items(), key=lambda item: item[1], reverse=True)
    return HistoryReport(
        points=points,
        contributor_totals=contributor_rank,
    )


def collectSpikePoints(history_report: HistoryReport) -> list[dict[str, int]]:
    spike_points: list[dict[str, int]] = []
    ranked_points = sorted(
        ((index, point.delta) for index, point in enumerate(history_report.points) if point.delta >= MIN_SPIKE_DELTA),
        key=lambda item: item[1],
        reverse=True,
    )[:MAX_SPIKES]
    for point_index, delta in sorted(ranked_points, key=lambda item: item[0]):
        spike_points.append({"point_index": point_index, "delta": delta})
    return spike_points
