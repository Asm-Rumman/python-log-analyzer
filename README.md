# Python Log Analyzer

A command-line tool that reads a web server access log (Apache or Nginx, Common or Combined Log Format) and prints a clear summary: traffic, top pages, top visitors, error pages, and a requests-per-hour chart.

This is a learning project built to practise Python packaging, parsing, testing and command-line design. The sample log in <code>sample/</code> is generated demo data with documentation-range IP addresses, not real traffic.

## Problem it solves

Access logs are long and hard to read. When a site feels slow or pages are failing, you want quick answers: which pages are busiest, which URLs return errors, and when the traffic peaks. This tool answers those questions from one command, with no dependencies and no database.

## Features

- Parses Common and Combined Log Format lines (query strings are removed so one page counts once)
- Summary: total requests, unique visitors (by IP), bytes sent, time period, status classes, HTTP methods
- Top N paths, top N visitors and most common error responses (4xx and 5xx)
- Requests-per-hour bar chart in the terminal
- Output as plain text, JSON or Markdown (<code>--format</code>)
- Reads a file or standard input (<code>-</code>), so it works in pipes
- Counts and reports lines it could not parse instead of crashing
- <code>--max-error-rate</code> exits with status 2 when too many responses are errors, which is useful in scripts and monitoring jobs
- Pure standard library, Python 3.9 or newer

## Tech stack

Python 3.9+, standard library only (argparse, re, dataclasses, collections, json). Tests use pytest.

## Project structure

~~~
python-log-analyzer/
├── pyproject.toml          # package metadata and the loganalyzer command
├── src/loganalyzer/
│   ├── __init__.py
│   ├── __main__.py         # enables: python -m loganalyzer
│   ├── parser.py           # log line -> LogEntry
│   ├── stats.py            # entries -> Summary, error_rate
│   ├── report.py           # Summary -> text / JSON / Markdown
│   └── cli.py              # command-line interface
├── tests/                  # pytest tests for parser, stats, report and CLI
├── sample/access.log       # 60 demo requests plus one invalid line
└── docs/log-formats.md     # supported formats and edge cases
~~~

## Setup

~~~
git clone https://github.com/Asm-Rumman/python-log-analyzer.git
cd python-log-analyzer
python -m venv .venv
source .venv/bin/activate          # Windows: .venv\Scripts\activate
pip install -e ".[test]"
~~~

You can also run it without installing: <code>PYTHONPATH=src python -m loganalyzer sample/access.log</code>.

## Usage

~~~
loganalyzer sample/access.log
loganalyzer sample/access.log --top 10
loganalyzer sample/access.log --format json
loganalyzer sample/access.log --format markdown > report.md
cat sample/access.log | loganalyzer -
loganalyzer sample/access.log --max-error-rate 0.1   # exit code 2 if more than 10% of requests failed
~~~

Example output for <code>loganalyzer sample/access.log --top 3</code>:

~~~
Access log summary
==================
Requests:        60
Unique visitors: 6
Data sent:       1.0 MB
Period:          2026-10-10T08:01:50+06:00 to 2026-10-10T20:59:22+06:00

Status classes: 2xx=48, 3xx=6, 4xx=4, 5xx=2
Methods:        GET=57, POST=3

Top paths
     17  /
     10  /products
     10  /static/app.css

Most common errors
      4  404 /missing-page
      1  500 /
      1  500 /products

Requests per hour
  08:00     3  ####
  09:00    12  ################
  15:00    15  ####################
  ...
Skipped 1 line(s) that were not in the expected format.
~~~

(The top visitors list and the remaining hours are shortened here.)

## Running the tests

~~~
pytest
~~~

There are 20 tests covering the parser (valid, invalid and edge-case lines), the statistics, the three report formats and the command-line interface including exit codes. All pass on Python 3.12.

## Limitations and next steps

- Only Common and Combined Log Format; custom or JSON log formats are not supported
- "Unique visitors" counts distinct IP addresses, so people behind one network count once and bots are included
- No bot filtering, no geolocation and no compressed-file support (pipe <code>zcat</code> output in instead)
- The whole file is loaded into memory, which is fine for logs up to a few hundred megabytes but not for huge ones
- Ideas for later: streaming mode, filter by date or status, user-agent grouping, a custom format option

See <code>docs/log-formats.md</code> for details on supported lines.
