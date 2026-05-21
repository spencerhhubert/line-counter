from __future__ import annotations

from line_counter.models import CurrentReport, HistoryReport
from line_counter.git_history import collectSpikePoints


def anonymizeContributorLabels(contributor_totals: list[tuple[str, int]]) -> tuple[list[tuple[str, int]], dict[str, str]]:
    labels: list[tuple[str, int]] = []
    label_map: dict[str, str] = {}
    for index, (contributor_name, line_count) in enumerate(contributor_totals, start=1):
        label = f"Contributor {index}"
        labels.append((label, line_count))
        label_map[contributor_name] = label
    return labels, label_map


def buildChartPayload(current_report: CurrentReport, history_report: HistoryReport) -> dict[str, object]:
    area_labels = [area.name for area in current_report.areas if area.lines > 0]
    area_values = [area.lines for area in current_report.areas if area.lines > 0]
    language_labels = [name for name, lines in current_report.overall_language_counts if lines > 0]
    language_values = [lines for _, lines in current_report.overall_language_counts if lines > 0]
    history_dates = [point.date for point in history_report.points]
    history_totals = [point.total_lines for point in history_report.points]
    spike_points = collectSpikePoints(history_report)
    contributor_totals, contributor_label_map = anonymizeContributorLabels(history_report.contributor_totals)
    contributor_reverse_map = {label: name for name, label in contributor_label_map.items()}
    area_series: dict[str, list[int]] = {}
    language_series: dict[str, list[int]] = {}
    contributor_series: dict[str, list[int]] = {}
    for point in history_report.points:
        for area_name in point.top_area_lines:
            area_series.setdefault(area_name, [])
        for language_name in point.top_language_lines:
            language_series.setdefault(language_name, [])
        for contributor_name in point.contributor_lines:
            contributor_series.setdefault(contributor_label_map.get(contributor_name, contributor_name), [])
        for area_name in area_series:
            area_series[area_name].append(point.top_area_lines.get(area_name, 0))
        for language_name in language_series:
            language_series[language_name].append(point.top_language_lines.get(language_name, 0))
        for contributor_name in contributor_series:
            original_name = contributor_reverse_map.get(contributor_name, contributor_name)
            contributor_series[contributor_name].append(point.contributor_lines.get(original_name, 0))
    return {
        "area_labels": area_labels,
        "area_values": area_values,
        "language_labels": language_labels,
        "language_values": language_values,
        "history_dates": history_dates,
        "history_totals": history_totals,
        "area_series": area_series,
        "language_series": language_series,
        "contributor_series": contributor_series,
        "contributor_totals": contributor_totals[:15],
        "spike_points": spike_points,
    }
