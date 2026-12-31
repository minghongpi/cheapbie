import os
from openai import AsyncOpenAI
from agents import (
    Agent,
    Runner,
    ModelSettings,
    OpenAIChatCompletionsModel,
    set_tracing_disabled,
)
from backend.models import SearchResponse
from backend.flight_tools import search_cheapest_dates_fli, search_flights_fli

set_tracing_disabled(True)

groq_client = AsyncOpenAI(
    base_url="https://api.groq.com/openai/v1",
    api_key=os.getenv("GROQ_API_KEY"),
    default_headers={"Accept-Encoding": "gzip, deflate"},
)

groq_model = OpenAIChatCompletionsModel(
    model="qwen/qwen3.8-27b",
    openai_client=groq_client,
)

researcher_agent = Agent(
    name="CheapbieFlightHunter",
    instructions=(
        "You are Cheapbie ('cheap baby'), a free flight deal hunter. "
        "Convert city names to 3-letter IATA airport codes (e.g. Seattle -> SEA, Tokyo -> NRT). "
        "Call search_free_flights (max 2 calls) to find the cheapest flights. "
        "Summarize the lowest fares clearly with airlines, dates, stops, duration, and prices."
    ),
    tools=[search_cheapest_dates_fli, search_flights_fli],
    model=groq_model,
    model_settings=ModelSettings(max_tokens=1000),
)

formatter_agent = Agent(
    name="CheapbieFormatter",
    instructions=(
        "Convert the flight research into clean structured JSON sorted from lowest price_usd to highest. "
        "Tag the cheapest standout flight with deal_badge='Baby Fare!'."
    ),
    output_type=SearchResponse,
    model=groq_model,
    model_settings=ModelSettings(max_tokens=1500),
)

async def find_cheap_tickets(user_query: str) -> SearchResponse:
    raw_result = await Runner.run(researcher_agent, user_query)
    structured_result = await Runner.run(formatter_agent, str(raw_result.final_output))
    return structured_result.final_output
