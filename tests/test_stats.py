from loganalyzer.parser import parse_line
from loganalyzer.stats import error_rate, status_class, summarise


def make(ip, hour, path, status, size=100, method="GET"):
    line = f'{ip} - - [10/Oct/2026:{hour:02d}:00:00 +0600] "{method} {path} HTTP/1.1" {status} {size}'
    return parse_line(line)


ENTRIES = [
    make("1.1.1.1", 9, "/", 200, 1000),
    make("1.1.1.1", 9, "/", 200, 1000),
    make("2.2.2.2", 10, "/about", 200, 500),
    make("3.3.3.3", 10, "/missing", 404, 0),
    make("3.3.3.3", 14, "/api", 500, 0, method="POST"),
]


def test_status_class():
    assert status_class(204) == "2xx"
    assert status_class(404) == "4xx"


def test_summary_totals():
    s = summarise(ENTRIES)
    assert s.total_requests == 5
    assert s.unique_visitors == 3
    assert s.total_bytes == 2500
    assert s.status_classes == {"2xx": 3, "4xx": 1, "5xx": 1}
    assert s.methods == {"GET": 4, "POST": 1}


def test_top_lists_are_sorted_and_limited():
    s = summarise(ENTRIES, top=2)
    assert s.top_paths[0] == ("/", 2)
    assert len(s.top_paths) == 2
    assert s.top_ips[0][1] == 2
    assert ("404 /missing", 1) in s.top_errors


def test_requests_per_hour_and_period():
    s = summarise(ENTRIES)
    assert s.requests_per_hour == {9: 2, 10: 2, 14: 1}
    assert s.first_seen < s.last_seen


def test_empty_input():
    s = summarise([])
    assert s.total_requests == 0
    assert error_rate([]) == 0.0


def test_error_rate():
    assert error_rate(ENTRIES) == 0.4
