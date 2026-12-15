from enum import StrEnum
from typing import Annotated

from pydantic import StringConstraints
from sqlmodel import Field, SQLModel


class SpotStatus(StrEnum):
    free = "free"
    occupied = "occupied"


LABEL_MAX_LENGTH = 10

# Validation rules for a label coming from the client, e.g. "A-12".
Label = Annotated[
    str,
    StringConstraints(
        strip_whitespace=True,
        min_length=1,
        max_length=LABEL_MAX_LENGTH,
        pattern=r"^[A-Za-z0-9-]+$",
    ),
]


class Spot(SQLModel, table=True):
    """Database table."""

    id: int | None = Field(default=None, primary_key=True)
    label: str = Field(max_length=LABEL_MAX_LENGTH, unique=True, index=True)
    status: SpotStatus = SpotStatus.free


class SpotCreate(SQLModel):
    """Request body for POST /spots."""

    label: Label
    status: SpotStatus = SpotStatus.free


class SpotUpdate(SQLModel):
    """Request body for PATCH /spots/{id}. Every field is optional."""

    label: Label | None = None
    status: SpotStatus | None = None


class SpotRead(SQLModel):
    """Response body for a single spot."""

    id: int
    label: str
    status: SpotStatus
