import pytest 
import logging
from app import parse_line, process_file, get_summary, create_app

SAMPLE_LINES = [
    "1 | INFO |This is an info message",
    "2 | TIMEOUT |This is an timeout message",
    "3 | ERROR |This is an error message",
    "INVALID",
]

def test_parse_line_valid():
    record_id, status, message = parse_line(SAMPLE_LINES[0])

    assert record_id == 1
    assert status == "INFO"
    assert message == "This is an info message"

def test_parse_line_invalid(caplog):
    with caplog.at_level(logging.INFO):
        record_id, status, message = parse_line(SAMPLE_LINES[3])
        assert "[+] Failed to parse line: INVALID. Skipping broken record." in caplog.text
        assert record_id == None
        assert status == None
        assert message == None


def test_():
    pass
    