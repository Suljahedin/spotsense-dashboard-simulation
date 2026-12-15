import random
from typing import Annotated

from fastapi import APIRouter, Depends, HTTPException, status
from sqlmodel import Session, select

from app.database import get_session
from app.models import Spot, SpotCreate, SpotRead, SpotStatus, SpotUpdate

router = APIRouter(prefix="/spots", tags=["spots"])

FLIP_CHANCE = 0.3

SessionDep = Annotated[Session, Depends(get_session)]


def get_spot_or_404(session: Session, spot_id: int) -> Spot:
    spot = session.get(Spot, spot_id)
    if spot is None:
        raise HTTPException(status.HTTP_404_NOT_FOUND, "Spot not found")
    return spot


def ensure_label_is_free(session: Session, label: str, exclude_id: int | None = None) -> None:
    existing = session.exec(select(Spot).where(Spot.label == label)).first()
    if existing is not None and existing.id != exclude_id:
        raise HTTPException(status.HTTP_409_CONFLICT, f"Label '{label}' already exists")


@router.get("", response_model=list[SpotRead], summary="List all spots")
def list_spots(session: SessionDep):
    return session.exec(select(Spot).order_by(Spot.label)).all()


@router.get("/{spot_id}", response_model=SpotRead, summary="Get one spot")
def get_spot(spot_id: int, session: SessionDep):
    return get_spot_or_404(session, spot_id)


@router.post("", response_model=SpotRead, status_code=status.HTTP_201_CREATED, summary="Create a spot")
def create_spot(spot_in: SpotCreate, session: SessionDep):
    ensure_label_is_free(session, spot_in.label)
    spot = Spot.model_validate(spot_in)
    session.add(spot)
    session.commit()
    session.refresh(spot)
    return spot


@router.post("/simulate", response_model=list[SpotRead], summary="Simulate sensor readings")
def simulate_sensors(session: SessionDep):
    """Randomly flip the status of some spots (each has a 30% chance) and return all spots."""
    spots = session.exec(select(Spot)).all()
    to_flip = [spot for spot in spots if random.random() < FLIP_CHANCE]
    # Always change at least one spot so the button never looks broken.
    if not to_flip and spots:
        to_flip = [random.choice(spots)]
    for spot in to_flip:
        spot.status = SpotStatus.occupied if spot.status == SpotStatus.free else SpotStatus.free
        session.add(spot)
    session.commit()
    return list_spots(session)


@router.patch("/{spot_id}", response_model=SpotRead, summary="Update label and/or status")
def update_spot(spot_id: int, spot_in: SpotUpdate, session: SessionDep):
    spot = get_spot_or_404(session, spot_id)
    # exclude_none: fields that are missing or null are left unchanged.
    changes = spot_in.model_dump(exclude_none=True)
    if "label" in changes:
        ensure_label_is_free(session, changes["label"], exclude_id=spot.id)
    spot.sqlmodel_update(changes)
    session.add(spot)
    session.commit()
    session.refresh(spot)
    return spot


@router.delete("/{spot_id}", status_code=status.HTTP_204_NO_CONTENT, summary="Delete a spot")
def delete_spot(spot_id: int, session: SessionDep):
    spot = get_spot_or_404(session, spot_id)
    session.delete(spot)
    session.commit()
