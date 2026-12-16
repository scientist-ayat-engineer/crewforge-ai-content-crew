"""Pydantic request models."""
from pydantic import BaseModel, Field, field_validator


class RunRequest(BaseModel):
    topic: str = Field(..., min_length=3, max_length=200, description="Topic to research")

    @field_validator("topic")
    @classmethod
    def clean_topic(cls, value: str) -> str:
        value = " ".join(value.split())
        if len(value) < 3:
            raise ValueError("Topic must be at least 3 characters long")
        return value
