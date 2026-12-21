"""Summary statistics over parsed log entries."""
from collections import Counter
from dataclasses import dataclass, field
from typing import Dict, List, Sequence, Tuple

from .parser import LogEntry


@dataclass
class Summary:
    total_requests: int = 0
    unique_visitors: int = 0
    total_bytes: int = 0
    status_classes: Dict[str, int] = field(default_factory=dict)
    top_paths: List[Tuple[str, int]] = field(default_factory=list)
    top_ips: List[Tuple[str, int]] = field(default_factory=list)
    top_errors: List[Tuple[str, int]] = field(default_factory=list)
    requests_per_hour: Dict[int, int] = field(default_factory=dict)
    methods: Dict[str, int] = field(default_factory=dict)
    first_seen: str = ""
    last_seen: str = ""


def status_class(status: int) -> str:
    return f"{status // 100}xx"


def summarise(entries: Sequence[LogEntry], top: int = 5) -> Summary:
    """Build a Summary. 'top' limits each top-N list."""
    summary = Summary()
    if not entries:
        return summary

    paths = Counter(e.path for e in entries)
    ips = Counter(e.ip for e in entries)
    errors = Counter(f"{e.status} {e.path}" for e in entries if e.status >= 400)
    classes = Counter(status_class(e.status) for e in entries)
    hours = Counter(e.time.hour for e in entries)
    methods = Counter(e.method for e in entries)

    summary.total_requests = len(entries)
    summary.unique_visitors = len(ips)
    summary.total_bytes = sum(e.size for e in entries)
    summary.status_classes = dict(sorted(classes.items()))
    summary.top_paths = paths.most_common(top)
    summary.top_ips = ips.most_common(top)
    summary.top_errors = errors.most_common(top)
    summary.requests_per_hour = dict(sorted(hours.items()))
    summary.methods = dict(sorted(methods.items()))
    ordered = sorted(e.time for e in entries)
    summary.first_seen = ordered[0].isoformat()
    summary.last_seen = ordered[-1].isoformat()
    return summary


def error_rate(entries: Sequence[LogEntry]) -> float:
    """Share of requests with a 4xx or 5xx status, between 0.0 and 1.0."""
    if not entries:
        return 0.0
    bad = sum(1 for e in entries if e.status >= 400)
    return bad / len(entries)
