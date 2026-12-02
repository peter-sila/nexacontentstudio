
from pydantic import BaseModel, Field, field_validator


class ContentIdeaCreate(BaseModel):
    Topic: str = Field(min_length=3, max_length=500)
    Niche: str = Field(min_length=2, max_length=150)
    Target_Platform: str = Field(min_length=2, max_length=50)
    Content_Type: str = Field(min_length=2, max_length=100)
    Target_Audience: str = Field(min_length=2, max_length=200)
    Keywords: str = Field(default="", max_length=1000)
    Priority: str = Field(default="Medium", max_length=30)

    @field_validator(
        "Topic",
        "Niche",
        "Target_Platform",
        "Content_Type",
        "Target_Audience",
        "Keywords",
        "Priority",
        mode="before",
    )
    @classmethod
    def strip_whitespace(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value


class ContentIdeaUpdate(BaseModel):
    Topic: str | None = Field(default=None, min_length=3, max_length=500)
    Niche: str | None = Field(default=None, min_length=2, max_length=150)
    Target_Platform: str | None = Field(default=None, max_length=50)
    Content_Type: str | None = Field(default=None, max_length=100)
    Target_Audience: str | None = Field(default=None, max_length=200)
    Keywords: str | None = Field(default=None, max_length=1000)
    Priority: str | None = Field(default=None, max_length=30)

    @field_validator(
        "Topic",
        "Niche",
        "Target_Platform",
        "Content_Type",
        "Target_Audience",
        "Keywords",
        "Priority",
        mode="before",
    )
    @classmethod
    def strip_whitespace(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator(
        "Topic",
        "Niche",
        "Target_Platform",
        "Content_Type",
        "Target_Audience",
        "Priority",
    )
    @classmethod
    def reject_empty_values(cls, value):
        if value is not None and not value:
            raise ValueError("This field cannot be empty.")
        return value
