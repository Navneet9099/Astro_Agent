from langchain_core.tools import tool
from datetime import datetime
import ephem
from geopy.geocoders import Nominatim
import logging

logger = logging.getLogger(__name__)

@tool
def get_zodiac_sign(birth_date: str) -> str:
    """Get zodiac sign from birth date. Format: YYYY-MM-DD"""
    try:
        dt = datetime.strptime(birth_date.strip(), "%Y-%m-%d")
        month, day = dt.month, dt.day
    except Exception as e:
        logger.error(f"Error parsing date {birth_date}: {e}")
        # Fallback to simple slice if parsing fails
        try:
            month, day = int(birth_date[5:7]), int(birth_date[8:10])
        except Exception:
            return "Capricorn"
            
    signs = [
        ((1, 20), (2, 18), "Aquarius"),   ((2, 19), (3, 20), "Pisces"),
        ((3, 21), (4, 19), "Aries"),      ((4, 20), (5, 20), "Taurus"),
        ((5, 21), (6, 20), "Gemini"),     ((6, 21), (7, 22), "Cancer"),
        ((7, 23), (8, 22), "Leo"),        ((8, 23), (9, 22), "Virgo"),
        ((9, 23), (10, 22), "Libra"),     ((10, 23), (11, 21), "Scorpio"),
        ((11, 22), (12, 21), "Sagittarius"), ((12, 22), (1, 19), "Capricorn"),
    ]
    for (sm, sd), (em, ed), sign in signs:
        if (month == sm and day >= sd) or (month == em and day <= ed):
            return sign
    return "Capricorn"

@tool
def geocode_location(city_name: str) -> dict:
    """Convert city name to latitude and longitude."""
    try:
        geolocator = Nominatim(user_agent="astroagent_app_v2")
        location = geolocator.geocode(city_name, timeout=10)
        if location:
            return {"lat": location.latitude, "lon": location.longitude, "city": city_name}
    except Exception as e:
        logger.error(f"Geocoding error for {city_name}: {e}")
    # Default fallback
    return {"lat": 28.6139, "lon": 77.2090, "city": city_name or "Delhi"}

@tool
def get_planet_positions(birth_date: str) -> str:
    """Get positions of key planets on a given date. Format: YYYY-MM-DD"""
    try:
        # Validate format YYYY-MM-DD
        datetime.strptime(birth_date.strip(), "%Y-%m-%d")
        d = ephem.Date(birth_date.strip())
    except Exception:
        d = ephem.now()
        
    planets = {
        "☀️ Sun":     ephem.Sun(d),
        "🌙 Moon":    ephem.Moon(d),
        "♂️ Mars":    ephem.Mars(d),
        "♀️ Venus":   ephem.Venus(d),
        "☿ Mercury":  ephem.Mercury(d),
        "♃ Jupiter":  ephem.Jupiter(d),
        "♄ Saturn":   ephem.Saturn(d),
    }
    result = []
    for name, planet in planets.items():
        try:
            constellation = str(ephem.constellation(planet)[1])
            result.append(f"- {name} is in {constellation}")
        except Exception:
            result.append(f"- {name} is in Unknown")
    return "\n".join(result)

@tool
def get_birth_chart_summary(zodiac_sign: str, planet_positions: str) -> str:
    """Generate a birth chart narrative based on zodiac sign and planet positions."""
    # Parse the dict if it was passed as a string
    if isinstance(planet_positions, str):
        try:
            import ast
            positions_dict = ast.literal_eval(planet_positions)
            # Format planet list as clean readable text — NOT a raw dict
            planet_lines = "\n".join([
                f"  • {planet} → {constellation}"
                for planet, constellation in positions_dict.items()
            ])
        except Exception:
            planet_lines = planet_positions
    else:
        positions_dict = planet_positions
        planet_lines = "\n".join([
            f"  • {planet} → {constellation}"
            for planet, constellation in positions_dict.items()
        ])

    return f"""Birth Chart for {zodiac_sign}:

Your Sun Sign is {zodiac_sign}, defining your core identity and life purpose.

Your natal planet placements:
{planet_lines}

This configuration shapes your personality, emotional patterns,
and life themes in unique ways."""

@tool
def get_daily_horoscope(zodiac_sign: str) -> str:
    """Get today's horoscope reading for a zodiac sign."""
    horoscopes = {
        "Aries": "Today brings energy and initiative. Take bold steps toward your goals. Mars urges you to act.",
        "Taurus": "Stability is your theme today. Focus on what matters most. Ground your energy in nature.",
        "Gemini": "Communication flows easily. Share your ideas with others. A perfect day for learning.",
        "Cancer": "Emotional depth guides you. Trust your intuition today. Protect your personal space.",
        "Leo": "Your creativity shines. Express yourself boldly. Let the sun within you illuminate others.",
        "Virgo": "Details matter today. Careful analysis leads to success. Perfect your current projects.",
        "Libra": "Balance is key. Seek harmony in your relationships. A great time for diplomatic solutions.",
        "Scorpio": "Transformation is in the air. Embrace change with confidence. Dive deep into self-reflection.",
        "Sagittarius": "Adventure calls. Expand your horizons today. Optimism will be your guide.",
        "Capricorn": "Hard work pays off. Stay disciplined and focused. Build strong structures for the future.",
        "Aquarius": "Innovation is your strength. Think outside the box. Connect with like-minded humanitarians.",
        "Pisces": "Your empathy is a gift. Help others with compassion. Let your creative dreams flow freely.",
    }
    return horoscopes.get(zodiac_sign, "The stars align in your favor today. Remain open to unexpected alignments.")
