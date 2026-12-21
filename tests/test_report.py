import json

from loganalyzer.parser import parse_with_stats
from loganalyzer.report import as_json, as_markdown, as_text, human_bytes
from loganalyzer.stats import summarise

LINES = [
    '1.1.1.1 - - [10/Oct/2026:09:00:00 +0600] "GET / HTTP/1.1" 200 2048',
    '2.2.2.2 - - [10/Oct/2026:09:30:00 +0600] "GET /nope HTTP/1.1" 404 0',
]


def summary():
    entries, _ = parse_with_stats(LINES)
    return summarise(entries)


def test_human_bytes():
    assert human_bytes(10) == "10 B"
    assert human_bytes(2048) == "2.0 KB"
    assert human_bytes(5 * 1024 * 1024) == "5.0 MB"


def test_text_report_mentions_key_numbers():
    text = as_text(summary(), skipped=3)
    assert "Requests:        2" in text
    assert "404 /nope" in text
    assert "Skipped 3 line(s)" in text


def test_json_report_is_valid_json():
    data = json.loads(as_json(summary(), skipped=1))
    assert data["total_requests"] == 2
    assert data["skipped_lines"] == 1


def test_markdown_report_has_tables():
    md = as_markdown(summary())
    assert md.startswith("# Access log summary")
    assert "| Requests | Path |" in md


def test_empty_summary_message():
    entries, _ = parse_with_stats([])
    assert as_text(summarise(entries)) == "No valid log entries found."
