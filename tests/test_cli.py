import json
import os

from loganalyzer.cli import main

SAMPLE = os.path.join(os.path.dirname(__file__), "..", "sample", "access.log")


def test_text_output(capsys):
    assert main([SAMPLE]) == 0
    out = capsys.readouterr().out
    assert "Access log summary" in out
    assert "Skipped 1 line(s)" in out


def test_json_output(capsys):
    assert main([SAMPLE, "--format", "json", "--top", "3"]) == 0
    data = json.loads(capsys.readouterr().out)
    assert data["total_requests"] == 60
    assert len(data["top_paths"]) == 3


def test_missing_file_returns_error(capsys):
    assert main(["no-such-file.log"]) == 1
    assert "cannot read" in capsys.readouterr().err


def test_invalid_top(capsys):
    assert main([SAMPLE, "--top", "0"]) == 1


def test_error_rate_limit(capsys):
    assert main([SAMPLE, "--max-error-rate", "0.0"]) == 2
    assert main([SAMPLE, "--max-error-rate", "1.0"]) == 0
