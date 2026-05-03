import sys
from unittest.mock import MagicMock

# Mock patchright before importing search_fares
mock_patchright = MagicMock()
sys.modules["patchright"] = mock_patchright
sys.modules["patchright.sync_api"] = mock_patchright

import pytest
from urllib.parse import urlparse, parse_qs
from search_fares import build_url, parse_flight_block

def test_build_url_oneway():
    url = build_url("SJC", "DEN", "2026-05-15")
    parsed = urlparse(url)
    params = parse_qs(parsed.query)

    assert "southwest.com" in parsed.netloc
    assert params["originationAirportCode"][0] == "SJC"
    assert params["destinationAirportCode"][0] == "DEN"
    assert params["departureDate"][0] == "2026-05-15"
    assert params["tripType"][0] == "oneway"
    assert params["fareType"][0] == "USD"
    # returnDate is empty string, but parse_qs might omit it if it's literally k=
    assert params.get("returnDate", [""])[0] == ""

def test_build_url_roundtrip():
    url = build_url("SJC", "DEN", "2026-05-15", "2026-05-18")
    parsed = urlparse(url)
    params = parse_qs(parsed.query)

    assert params["departureDate"][0] == "2026-05-15"
    assert params["returnDate"][0] == "2026-05-18"
    assert params["tripType"][0] == "roundtrip"

def test_build_url_points():
    url = build_url("SJC", "DEN", "2026-05-15", fare_type="POINTS")
    parsed = urlparse(url)
    params = parse_qs(parsed.query)

    assert params["fareType"][0] == "POINTS"

def test_parse_flight_block_cash():
    text = """
    # 123/456
    10:00AM
    1:30PM
    Nonstop
    3h 30m
    277 Dollars
    350 Dollars
    420 Dollars
    500 Dollars
    View seats
    """
    flight = parse_flight_block(text)
    assert flight["flight_number"] == "123/456"
    assert flight["depart_time"] == "10:00AM"
    assert flight["arrive_time"] == "1:30PM"
    assert flight["stops"] == "Nonstop"
    assert flight["duration"] == "3h 30m"
    assert flight["fares"]["Basic"] == "$277"
    assert flight["fare_type"] == "cash"

def test_parse_flight_block_points():
    text = """
    # 789
    8:00AM
    11:00AM
    1 stop
    Change planes LAS
    3h 00m
    23,500 Points
    +$5.60
    30,000 Points
    +$5.60
    Unavailable
    Unavailable
    View seats
    """
    flight = parse_flight_block(text)
    assert flight["flight_number"] == "789"
    assert flight["stops"] == "1 stop"
    assert flight["connection"] == "LAS"
    assert flight["fares"]["Basic"] == "23,500 pts +$5.60"
    assert flight["fare_type"] == "points"

def test_parse_flight_block_unavailable():
    text = """
    # 555
    1:00PM
    4:00PM
    Nonstop
    3h 00m
    Unavailable
    Unavailable
    Unavailable
    Unavailable
    View seats
    """
    flight = parse_flight_block(text)
    assert flight["fares"]["Basic"] == "Unavail"
    assert flight["fares"]["Choice"] == "Unavail"

def test_parse_flight_block_low_inventory():
    text = """
    # 111
    9:00AM
    12:00PM
    Nonstop
    3h 00m
    150 Dollars
    2 left
    View seats
    """
    flight = parse_flight_block(text)
    assert flight.get("low_inventory") is True
