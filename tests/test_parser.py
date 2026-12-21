from loganalyzer.parser import parse_line, parse_with_stats

GOOD = '203.0.113.5 - - [10/Oct/2026:13:55:36 +0600] "GET /index.html?x=1 HTTP/1.1" 200 2326 "-" "Mozilla/5.0"'
COMMON = '203.0.113.5 - - [10/Oct/2026:13:55:36 +0600] "POST /api/items HTTP/1.1" 201 -'


def test_parses_combined_format():
    entry = parse_line(GOOD)
    assert entry.ip == "203.0.113.5"
    assert entry.method == "GET"
    assert entry.path == "/index.html"  # query string removed
    assert entry.status == 200
    assert entry.size == 2326
    assert entry.agent == "Mozilla/5.0"
    assert entry.time.hour == 13


def test_parses_common_format_with_dash_size():
    entry = parse_line(COMMON)
    assert entry.status == 201
    assert entry.size == 0
    assert entry.referrer is None


def test_invalid_lines_return_none():
    assert parse_line("") is None
    assert parse_line("not a log line") is None
    assert parse_line('1.2.3.4 - - [bad date] "GET / HTTP/1.1" 200 5') is None


def test_parse_with_stats_counts_skipped_but_not_blank_lines():
    entries, skipped = parse_with_stats([GOOD, "", "garbage", COMMON])
    assert len(entries) == 2
    assert skipped == 1
