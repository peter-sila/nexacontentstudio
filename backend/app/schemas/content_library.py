
from pydantic import BaseModel, Field, field_validator


class ContentUpdate(BaseModel):
    Topic: str | None = Field(
        default=None,
        min_length=3,
        max_length=500,
    )

    Caption: str | None = Field(
        default=None,
        max_length=5000,
    )

    Content_Body: str | None = Field(
        default=None,
        max_length=15000,
    )

    Hashtags: str | None = Field(
        default=None,
        max_length=2000,
    )

    Call_To_Action: str | None = Field(
        default=None,
        max_length=1000,
    )

    @field_validator(
        "Topic",
        "Caption",
        "Content_Body",
        "Hashtags",
        "Call_To_Action",
        mode="before",
    )
    @classmethod
    def strip_whitespace(cls, value):
        if isinstance(value, str):
            return value.strip()
        return value

    @field_validator(
        "Topic",
        "Caption",
        "Content_Body",
        "Hashtags",
        "Call_To_Action",
    )
    @classmethod
    def reject_empty_values(cls, value):
        if value is not None and not value:
            raise ValueError("Field cannot be empty.")

        return value
