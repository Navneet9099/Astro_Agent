import pytest
import sys
from pathlib import Path

# Resolve root path robustly
ROOT_DIR = Path(__file__).resolve().parent.parent
sys.path.insert(0, str(ROOT_DIR))

# Enforce UTF-8 encoding on Windows to prevent UnicodeEncodeError in console output
if sys.platform.startswith('win'):
    sys.stdout.reconfigure(encoding='utf-8')
    sys.stderr.reconfigure(encoding='utf-8')

from agent.tools import (
    get_zodiac_sign, geocode_location,
    get_planet_positions, get_birth_chart_summary,
    get_daily_horoscope
)

# ── TOOL 1: get_zodiac_sign ─────────────────────────────
class TestGetZodiacSign:
    def test_pisces(self):
        result = get_zodiac_sign.invoke({"birth_date": "1999-03-15"})
        assert "Pisces" in result, f"Expected Pisces, got: {result}"

    def test_aries(self):
        result = get_zodiac_sign.invoke({"birth_date": "2000-04-05"})
        assert "Aries" in result, f"Expected Aries, got: {result}"

    def test_capricorn(self):
        result = get_zodiac_sign.invoke({"birth_date": "1995-01-10"})
        assert "Capricorn" in result, f"Expected Capricorn, got: {result}"

    def test_leo(self):
        result = get_zodiac_sign.invoke({"birth_date": "1998-08-10"})
        assert "Leo" in result, f"Expected Leo, got: {result}"

    def test_cancer_boundary(self):
        # June 21 is first day of Cancer
        result = get_zodiac_sign.invoke({"birth_date": "1997-06-21"})
        assert "Cancer" in result, f"Expected Cancer at boundary, got: {result}"

    def test_returns_string(self):
        result = get_zodiac_sign.invoke({"birth_date": "1990-12-25"})
        assert isinstance(result, str), "Should return a string"
        assert len(result) > 0, "Should not return empty string"

    def test_all_12_signs_covered(self):
        # Test one date per zodiac sign to make sure all 12 work
        test_dates = [
            ("1990-01-15", "Capricorn"), ("1990-02-10", "Aquarius"),
            ("1990-03-10", "Pisces"),    ("1990-04-10", "Aries"),
            ("1990-05-10", "Taurus"),    ("1990-06-10", "Gemini"),
            ("1990-07-10", "Cancer"),    ("1990-08-10", "Leo"),
            ("1990-09-10", "Virgo"),     ("1990-10-10", "Libra"),
            ("1990-11-10", "Scorpio"),   ("1990-12-10", "Sagittarius"),
        ]
        for date, expected in test_dates:
            result = get_zodiac_sign.invoke({"birth_date": date})
            assert expected in result, f"Date {date}: expected {expected}, got {result}"

# ── TOOL 2: geocode_location ────────────────────────────
class TestGeocodeLocation:
    def test_delhi(self):
        result = geocode_location.invoke({"city_name": "Delhi, India"})
        assert isinstance(result, dict), "Should return dict"
        assert "lat" in result and "lon" in result, "Should have lat/lon keys"
        assert 20 < result["lat"] < 35, f"Delhi lat should be ~28.6, got {result['lat']}"

    def test_mumbai(self):
        result = geocode_location.invoke({"city_name": "Mumbai"})
        assert "lat" in result
        assert isinstance(result["lat"], float), "lat should be float"

    def test_invalid_city_returns_fallback(self):
        # Invalid city should return fallback, not crash
        result = geocode_location.invoke({"city_name": "XYZFakeCityThatDoesNotExist12345"})
        assert "lat" in result, "Should return fallback coordinates on invalid city"
        assert "lon" in result

    def test_returns_city_name(self):
        result = geocode_location.invoke({"city_name": "Dehradun"})
        assert "city" in result, "Should include city name in result"

# ── TOOL 3: get_planet_positions ───────────────────────
class TestGetPlanetPositions:
    def test_returns_dict(self):
        result = get_planet_positions.invoke({"birth_date": "1999-03-15"})
        assert isinstance(result, dict), f"Should return dict, got {type(result)}"

    def test_contains_key_planets(self):
        result = get_planet_positions.invoke({"birth_date": "1999-03-15"})
        required = ["Sun", "Moon", "Mars", "Venus", "Mercury", "Jupiter", "Saturn"]
        for planet in required:
            assert planet in result, f"Missing planet: {planet}"

    def test_planet_values_are_strings(self):
        result = get_planet_positions.invoke({"birth_date": "2000-01-01"})
        for planet, constellation in result.items():
            assert isinstance(constellation, str), \
                f"{planet} value should be string, got {type(constellation)}"
            assert len(constellation) > 0, f"{planet} should not be empty"

    def test_different_dates_give_different_results(self):
        result1 = get_planet_positions.invoke({"birth_date": "1990-01-01"})
        result2 = get_planet_positions.invoke({"birth_date": "2000-06-15"})
        # Planet positions should differ for dates 10 years apart
        assert result1 != result2, "Different dates should give different planet positions"

# ── TOOL 4: get_birth_chart_summary ────────────────────
class TestGetBirthChartSummary:
    def test_returns_string(self):
        result = get_birth_chart_summary.invoke({
            "zodiac_sign": "Pisces",
            "planet_positions": "{'Sun': 'Pisces', 'Moon': 'Taurus'}"
        })
        assert isinstance(result, str), "Should return string"
        assert len(result) > 50, "Should return meaningful content"

    def test_includes_zodiac_sign(self):
        result = get_birth_chart_summary.invoke({
            "zodiac_sign": "Scorpio",
            "planet_positions": "{'Sun': 'Scorpio'}"
        })
        assert "Scorpio" in result, "Birth chart should mention the zodiac sign"

# ── TOOL 5: get_daily_horoscope ────────────────────────
class TestGetDailyHoroscope:
    def test_all_12_signs_have_horoscope(self):
        signs = ["Aries", "Taurus", "Gemini", "Cancer", "Leo", "Virgo",
                 "Libra", "Scorpio", "Sagittarius", "Capricorn", "Aquarius", "Pisces"]
        for sign in signs:
            result = get_daily_horoscope.invoke({"zodiac_sign": sign})
            assert isinstance(result, str), f"{sign} should return string"
            assert len(result) > 20, f"{sign} horoscope too short"

    def test_unknown_sign_returns_fallback(self):
        result = get_daily_horoscope.invoke({"zodiac_sign": "Ophiuchus"})
        assert isinstance(result, str), "Unknown sign should return fallback string"
        assert len(result) > 0, "Fallback should not be empty"
