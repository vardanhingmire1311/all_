from pydantic import BaseModel, Field


class ResearchPlan(BaseModel):
    topic: str
    search_queries: list[str] = Field(min_length=1)
    focus_areas: list[str] = Field(min_length=1)


class ResearchReport(BaseModel):
    title: str
    outline: list[str]
    report: str
    sources: list[str]
    word_count: int
