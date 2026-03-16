import pytest
from datetime import datetime
from src.utils.date_parser import parse_relative_date


def test_parse_tomorrow():
    ref_date = datetime(2026, 3, 10)
    result = parse_relative_date("due tomorrow", reference_date=ref_date)
    assert result == "2026-03-11"


def test_parse_today():
    ref_date = datetime(2026, 3, 10)
    result = parse_relative_date("can you do this today", reference_date=ref_date)
    assert result == "2026-03-10"


def test_parse_in_days():
    ref_date = datetime(2026, 3, 10)
    result = parse_relative_date("finish in 3 days", reference_date=ref_date)
    assert result == "2026-03-13"


def test_parse_next_week():
    ref_date = datetime(2026, 3, 10)
    result = parse_relative_date("let's discuss next week", reference_date=ref_date)
    assert result == "2026-03-17"


def test_parse_unrecognized():
    ref_date = datetime(2026, 3, 10)
    result = parse_relative_date("due sometime soon", reference_date=ref_date)
    assert result == "due sometime soon"
