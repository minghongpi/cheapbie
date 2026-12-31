from pydantic import BaseModel, Field

class FlightDeal(BaseModel):
    airline: str
    origin: str
    destination: str
    depart_date: str
    return_date: str | None = None
    price_usd: float
    stops: int
    duration: str
    deal_badge: str = Field(description="Short tag like 'Baby Fare!' or 'Great Deal'")
    booking_hint: str

class SearchResponse(BaseModel):
    summary: str
    deals: list[FlightDeal]
