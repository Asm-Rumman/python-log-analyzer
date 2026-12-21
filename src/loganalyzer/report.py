"""Turn a Summary into text, JSON or Markdown."""
import json
from dataclasses import asdict

from .stats import Summary


def human_bytes(n: int) -> str:
    size = float(n)
    for unit in ("B", "KB", "MB", "GB"):
        if size < 1024 or unit == "GB":
            return f"{int(size)} B" if unit == "B" else f"{size:.1f} {unit}"
        size /= 1024
    return f"{n} B"


def as_json(summary: Summary, skipped: int = 0) -> str:
    data = asdict(summary)
    data["skipped_lines"] = skipped
    return json.dumps(data, indent=2, sort_keys=True)


def as_text(summary: Summary, skipped: int = 0) -> str:
    if summary.total_requests == 0:
        return "No valid log entries found."
    lines = [
        "Access log summary",
        "==================",
        f"Requests:        {summary.total_requests}",
        f"Unique visitors: {summary.unique_visitors}",
        f"Data sent:       {human_bytes(summary.total_bytes)}",
        f"Period:          {summary.first_seen} to {summary.last_seen}",
        "",
        "Status classes: " + ", ".join(f"{k}={v}" for k, v in summary.status_classes.items()),
        "Methods:        " + ", ".join(f"{k}={v}" for k, v in summary.methods.items()),
        "",
        "Top paths",
    ]
    lines += [f"  {count:>5}  {path}" for path, count in summary.top_paths]
    lines += ["", "Top visitors (IP)"]
    lines += [f"  {count:>5}  {ip}" for ip, count in summary.top_ips]
    if summary.top_errors:
        lines += ["", "Most common errors"]
        lines += [f"  {count:>5}  {label}" for label, count in summary.top_errors]
    lines += ["", "Requests per hour"]
    peak = max(summary.requests_per_hour.values())
    for hour, count in summary.requests_per_hour.items():
        bar = "#" * max(1, round(20 * count / peak))
        lines.append(f"  {hour:02d}:00  {count:>4}  {bar}")
    if skipped:
        lines += ["", f"Skipped {skipped} line(s) that were not in the expected format."]
    return "\n".join(lines)


def as_markdown(summary: Summary, skipped: int = 0) -> str:
    if summary.total_requests == 0:
        return "No valid log entries found."
    lines = [
        "# Access log summary",
        "",
        f"- Requests: **{summary.total_requests}**",
        f"- Unique visitors: **{summary.unique_visitors}**",
        f"- Data sent: **{human_bytes(summary.total_bytes)}**",
        "",
        "## Top paths",
        "",
        "| Requests | Path |",
        "|---:|---|",
    ]
    lines += [f"| {count} | {path} |" for path, count in summary.top_paths]
    if summary.top_errors:
        lines += ["", "## Most common errors", "", "| Requests | Status and path |", "|---:|---|"]
        lines += [f"| {count} | {label} |" for label, count in summary.top_errors]
    if skipped:
        lines += ["", f"_Skipped {skipped} line(s) in an unexpected format._"]
    return "\n".join(lines)


FORMATS = {"text": as_text, "json": as_json, "markdown": as_markdown}
