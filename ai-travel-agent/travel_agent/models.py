from pydantic import BaseModel, Field


class DayPlan(BaseModel):
    title: str
    morning: str
    afternoon: str
    evening: str


class Itinerary(BaseModel):
    summary: str
    days: list[DayPlan] = Field(min_length=1)
