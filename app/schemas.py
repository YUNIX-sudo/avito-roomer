from typing import Literal
import uuid

from pydantic import BaseModel, ConfigDict


class RoomerModel(BaseModel):
    model_config = ConfigDict(populate_by_name=True)


class DummyLoginRequest(RoomerModel):
    role: Literal["admin", "user"]


class RegisterRequest(RoomerModel):
    email: str
    password: str
    role: Literal["admin", "user"]


class LoginRequest(RoomerModel):
    email: str
    password: str


class RoomCreateRequest(RoomerModel):
    name: str
    description: str | None = None
    capacity: int | None = None


class ScheduleCreateRequest(RoomerModel):
    roomId: uuid.UUID | None = None
    daysOfWeek: list[int]
    startTime: str
    endTime: str


class BookingCreateRequest(RoomerModel):
    slotId: uuid.UUID
    createConferenceLink: bool = False
