from typing import TypedDict, Annotated, List, Optional
from langgraph.graph.message import add_messages

class AstroState(TypedDict):
    messages: Annotated[list, add_messages]  # conversation history
    birth_date: Optional[str]                  # YYYY-MM-DD
    birth_time: Optional[str]                  # HH:MM
    birth_city: Optional[str]                  # City Name
    zodiac_sign: Optional[str]                 # Determined zodiac
    planet_positions: Optional[dict]           # Determined planet positions
    reading: Optional[str]                     # Final synthesized reading
