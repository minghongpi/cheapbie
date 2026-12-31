import json
from agents import function_tool
from fli.models import Airport, DateSearchFilters, FlightSearchFilters, FlightSegment, PassengerInfo, TripType
from fli.search import SearchDates, SearchFlights

@function_tool
def search_cheapest_dates_fli(
    origin: str,
    destination: str,
    start_date: str,
    end_date: str,
    round_trip: bool = False,
) -> str:
    """
    Find the cheapest flight dates between two airports over a date range (YYYY-MM-DD) with no API key.
    origin and destination must be 3-letter IATA codes (e.g., SEA, NRT, LAX).
    """
    filters = DateSearchFilters(
        trip_type=TripType.ROUND_TRIP if round_trip else TripType.ONE_WAY,
        passenger_info=PassengerInfo(adults=1),
        flight_segments=[
            FlightSegment(
                departure_airport=[[Airport[origin.upper()], 0]],
                arrival_airport=[[Airport[destination.upper()], 0]],
                travel_date=start_date,
            )
        ],
        from_date=start_date,
        to_date=end_date,
    )
    results = SearchDates().search(filters) or []
    cheapest = sorted(results, key=lambda x: x.price)[:6]
    return json.dumps([
        {
            "depart_date": str(d.date[0]),
            "return_date": str(d.date[1]) if len(d.date) > 1 else None,
            "price_usd": d.price,
        }
        for d in cheapest
    ])

@function_tool
def search_flights_fli(
    origin: str,
    destination: str,
    outbound_date: str,
    return_date: str | None = None,
) -> str:
    """
    Search exact flight options and airlines on a given date (YYYY-MM-DD) using fli (free, no API key).
    """
    segments = [
        FlightSegment(
            departure_airport=[[Airport[origin.upper()], 0]],
            arrival_airport=[[Airport[destination.upper()], 0]],
            travel_date=outbound_date,
        )
    ]
    if return_date:
        segments.append(
            FlightSegment(
                departure_airport=[[Airport[destination.upper()], 0]],
                arrival_airport=[[Airport[origin.upper()], 0]],
                travel_date=return_date,
            )
        )

    filters = FlightSearchFilters(
        trip_type=TripType.ROUND_TRIP if return_date else TripType.ONE_WAY,
        passenger_info=PassengerInfo(adults=1),
        flight_segments=segments,
    )
    results = SearchFlights().search(filters) or []
    deals = []
    for f in results[:6]:
        first_leg = f.legs[0]
        deals.append({
            "airline": first_leg.airline.name,
            "origin": origin.upper(),
            "destination": destination.upper(),
            "depart_date": outbound_date,
            "return_date": return_date,
            "price_usd": f.price,
            "stops": f.stops,
            "duration_mins": f.duration,
        })
    return json.dumps({"flights": deals})
