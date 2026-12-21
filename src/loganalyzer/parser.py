"""Parsing of access log lines in Common / Combined Log Format."""
import re
from dataclasses import dataclass
from datetime import datetime
from typing import Iterable, Iterator, Optional

# 203.0.113.5 - - [10/Oct/2026:13:55:36 +0600] "GET /index.html HTTP/1.1" 200 2326 "-" "Mozilla/5.0"
LINE_RE = re.compile(
    r'^(?P<ip>\S+) \S+ \S+ \[(?P<time>[^\]]+)\] '
    r'"(?P<method>[A-Z]+) (?P<path>\S+)(?: (?P<protocol>[^"]*))?" '
    r'(?P<status>\d{3}) (?P<size>\d+|-)'
    r'(?: "(?P<referrer>[^"]*)" "(?P<agent>[^"]*)")?\s*$'
)

TIME_FORMAT = "%d/%b/%Y:%H:%M:%S %z"


@dataclass(frozen=True)
class LogEntry:
    ip: str
    time: datetime
    method: str
    path: str
    status: int
    size: int
    referrer: Optional[str] = None
    agent: Optional[str] = None


def parse_line(line: str) -> Optional[LogEntry]:
    """Parse one log line. Returns None when the line is not in the expected format."""
    match = LINE_RE.match(line.strip())
    if not match:
        return None
    try:
        when = datetime.strptime(match["time"], TIME_FORMAT)
    except ValueError:
        return None
    size = 0 if match["size"] == "-" else int(match["size"])
    path = match["path"].split("?", 1)[0]  # ignore the query string
    return LogEntry(
        ip=match["ip"],
        time=when,
        method=match["method"],
        path=path,
        status=int(match["status"]),
        size=size,
        referrer=match["referrer"],
        agent=match["agent"],
    )


def parse_lines(lines: Iterable[str]) -> Iterator[LogEntry]:
    """Yield entries for valid lines; count of skipped lines is available via parse_with_stats."""
    for line in lines:
        entry = parse_line(line)
        if entry is not None:
            yield entry


def parse_with_stats(lines: Iterable[str]):
    """Return (entries, skipped_count) for an iterable of lines. Blank lines are not counted."""
    entries, skipped = [], 0
    for line in lines:
        if not line.strip():
            continue
        entry = parse_line(line)
        if entry is None:
            skipped += 1
        else:
            entries.append(entry)
    return entries, skipped
