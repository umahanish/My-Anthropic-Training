"""MCP Quick Lab, scenario 2: a travel assistant server. Same one command, same test page.

    pip install fastmcp
    python travel_lab.py

Three small tools, each a different kind of work, all on built-in sample data (no extra API keys):
    flight_status("FA101")                    -> a lookup:      where and when the flight lands, gate, delay
    destination_weather("Paris")              -> another source: the weather where you land
    convert_currency(500, "QAR", "EUR")        -> a calculation: money for the trip

Then chain them, on the test page by hand, or with the agent (python agent_call.py --lab travel):
    "My flight FA101 lands today. What's the weather there, and how much is 500 riyals in the local currency?"

Airlines, flights, weather and exchange rates here are invented for training. Nothing is live.
"""
from __future__ import annotations

from fastmcp import FastMCP
from fastmcp.exceptions import ToolError

from lab_common import add_test_page, base_args, serve

mcp = FastMCP(
    "Travel Assistant Server",
    instructions="Sample travel data for training: fictional flights, sample weather, fixed sample exchange rates.",
)

# ------------------------------------------------------------------ sample data (fictional airlines, fixed day)
FLIGHTS = {
    "FA101": {"airline": "Falcon Air", "from": "Doha", "to": "Paris", "departs": "2026-12-19 08:10",
              "arrives": "2026-12-19 13:05", "status": "On time", "gate": "C12", "delay_minutes": 0},
    "DW220": {"airline": "Desert Wings", "from": "Doha", "to": "London", "departs": "2026-12-19 09:40",
              "arrives": "2026-12-19 14:20", "status": "Delayed", "gate": "B7", "delay_minutes": 55},
    "PA305": {"airline": "Pearl Airways", "from": "Doha", "to": "Singapore", "departs": "2026-12-19 02:15",
              "arrives": "2026-12-19 15:00", "status": "Landed", "gate": "A3", "delay_minutes": 0},
    "FA778": {"airline": "Falcon Air", "from": "Doha", "to": "Tokyo", "departs": "2026-12-19 21:30",
              "arrives": "2026-12-20 13:10", "status": "Cancelled", "gate": None, "delay_minutes": None},
}

WEATHER = {  # sample conditions for the lab day, in Celsius
    "paris": {"temp_c": 6, "conditions": "Light rain", "advice": "Pack an umbrella and a warm coat."},
    "london": {"temp_c": 8, "conditions": "Overcast", "advice": "A jacket is enough."},
    "singapore": {"temp_c": 30, "conditions": "Thunderstorms in the afternoon", "advice": "Light clothes, plan indoor time after 3 PM."},
    "tokyo": {"temp_c": 9, "conditions": "Clear and dry", "advice": "Layers for a cold evening."},
    "doha": {"temp_c": 24, "conditions": "Sunny", "advice": "Sunglasses."},
}

CITY_CURRENCY = {"paris": "EUR", "london": "GBP", "singapore": "SGD", "tokyo": "JPY", "doha": "QAR"}

# Sample units per 1 USD, fixed for the lab so every answer is checkable. Not live rates.
PER_USD = {"USD": 1.0, "QAR": 3.64, "EUR": 0.86, "GBP": 0.74, "SGD": 1.30, "JPY": 150.0, "INR": 85.0, "AED": 3.6725}


# ------------------------------------------------------------------ the tools
@mcp.tool()
def list_flights() -> list[dict]:
    """List the flights this server knows, with airline and route. Use it when the user gives no flight number."""
    return [{"flight": f, "airline": d["airline"], "route": f"{d['from']} to {d['to']}"} for f, d in FLIGHTS.items()]


@mcp.tool()
def flight_status(flight_number: str) -> dict:
    """Status of a flight by flight number (for example 'FA101'): destination city, arrival time, gate, delay."""
    key = flight_number.replace(" ", "").upper()
    if key not in FLIGHTS:
        raise ToolError(f"No flight {flight_number!r} today. Known flights: {', '.join(FLIGHTS)}.")
    return {"flight": key, **FLIGHTS[key]}


@mcp.tool()
def destination_weather(city: str) -> dict:
    """Today's weather in a city: temperature in Celsius, conditions, what to pack, and the local currency code."""
    key = city.strip().lower()
    if key not in WEATHER:
        raise ToolError(f"No weather for {city!r}. Cities with data: {', '.join(c.title() for c in WEATHER)}.")
    return {"city": city.strip().title(), **WEATHER[key], "local_currency": CITY_CURRENCY[key]}


@mcp.tool()
def convert_currency(amount: float, from_currency: str, to_currency: str) -> dict:
    """Convert an amount between currencies with ISO codes (QAR for Qatari riyals, EUR, GBP, USD, SGD, JPY, INR, AED).
    Uses fixed sample rates for training, not live rates."""
    src, dst = from_currency.strip().upper(), to_currency.strip().upper()
    for code in (src, dst):
        if code not in PER_USD:
            raise ToolError(f"Unknown currency {code!r}. Supported: {', '.join(PER_USD)}.")
    if amount < 0:
        raise ToolError("The amount must be zero or more.")
    rate = PER_USD[dst] / PER_USD[src]
    return {"amount": amount, "from": src, "to": dst, "rate": round(rate, 4), "result": round(amount * rate, 2),
            "note": "Sample rate for training, not a live rate."}


@mcp.prompt()
def trip_check(flight_number: str, amount_qar: float = 500) -> str:
    """A ready-made request that needs all three tools."""
    return (f"My flight is {flight_number}. Is it on time, what's the weather where I land, "
            f"and how much is {amount_qar} Qatari riyals in the local currency?")


SCENARIOS = [
    {"label": "1. Flight status: FA101", "tool": "flight_status", "args": {"flight_number": "FA101"}},
    {"label": "2. Weather: Paris", "tool": "destination_weather", "args": {"city": "Paris"}},
    {"label": "3. Convert 500 QAR to EUR", "tool": "convert_currency", "args": {"amount": 500, "from_currency": "QAR", "to_currency": "EUR"}},
    {"label": "4. Delayed flight: DW220", "tool": "flight_status", "args": {"flight_number": "DW220"}},
    {"label": "5. Error: unknown flight", "tool": "flight_status", "args": {"flight_number": "XX999"}},
]
add_test_page(mcp, SCENARIOS)


def main() -> None:
    a = base_args("Start the travel assistant lab server and open its test page.").parse_args()
    serve(mcp, a.port, not a.no_browser, [f"Sample data: {len(FLIGHTS)} flights, {len(WEATHER)} cities, {len(PER_USD)} currencies"])


if __name__ == "__main__":
    main()
