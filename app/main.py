import uuid
from contextlib import asynccontextmanager
from datetime import UTC, date, datetime
from typing import Annotated

import uvicorn
from fastapi import Depends, FastAPI, Query, Response
from fastapi.exceptions import RequestValidationError
from fastapi.responses import JSONResponse
from sqlalchemy import and_, func, select

from app.auth import (
    create_token,
    ensure_fixed_user,
    get_current_user,
    hash_password,
    login_user,
    require_role,
)
from app.db import engine, SessionDep
from app.errors import api_error
from app.models import Base, Booking, Room, Schedule, Slot, User
from app.schemas import (
    BookingCreateRequest,
    DummyLoginRequest,
    LoginRequest,
    RegisterRequest,
    RoomCreateRequest,
    ScheduleCreateRequest,
)
from app.slots import ensure_slots_for_date, list_free_slots, normalize_days, parse_hhmm


@asynccontextmanager
async def lifespan(application: FastAPI):
    async with engine.begin() as conn:
        await conn.run_sync(Base.metadata.create_all)
    yield


app = FastAPI(title="Room Booking Service", lifespan=lifespan)

UserDep = Annotated[User, Depends(get_current_user)]


@app.exception_handler(RequestValidationError)
async def validation_error_handler(request, exc):
    return JSONResponse(
        status_code=400,
        content={"error": {"code": "INVALID_REQUEST", "message": str(exc)}},
    )


def to_utc(value):
    if value is None:
        return None
    if value.tzinfo is None:
        return value.replace(tzinfo=UTC)
    return value.astimezone(UTC)


def user_dict(user):
    return {
        "id": str(user.id),
        "email": user.email,
        "role": user.role,
        "createdAt": to_utc(user.created_at).isoformat() if user.created_at else None,
    }


def room_dict(room):
    return {
        "id": str(room.id),
        "name": room.name,
        "description": room.description,
        "capacity": room.capacity,
        "createdAt": to_utc(room.created_at).isoformat() if room.created_at else None,
    }


def slot_dict(slot):
    return {
        "id": str(slot.id),
        "roomId": str(slot.room_id),
        "start": to_utc(slot.start).isoformat(),
        "end": to_utc(slot.end).isoformat(),
    }


def booking_dict(booking):
    return {
        "id": str(booking.id),
        "slotId": str(booking.slot_id),
        "userId": str(booking.user_id),
        "status": booking.status,
        "conferenceLink": booking.conference_link,
        "createdAt": to_utc(booking.created_at).isoformat() if booking.created_at else None,
    }


@app.get("/")
async def root():
    return {"status": "ok"}


@app.get("/_info")
async def info():
    return Response(status_code=200)


@app.post("/dummyLogin", tags=["Auth"])
async def dummy_login(payload: DummyLoginRequest, session: SessionDep):
    user_id = await ensure_fixed_user(payload.role, session)
    return {"token": create_token(str(user_id), payload.role)}


@app.post("/register", status_code=201, tags=["Auth"])
async def register(payload: RegisterRequest, session: SessionDep):
    existing = await session.scalar(select(User).where(User.email == payload.email))
    if existing:
        raise api_error(400, "INVALID_REQUEST", "email already exists")

    user = User(
        id=uuid.uuid4(),
        email=payload.email,
        role=payload.role,
        password_hash=hash_password(payload.password),
    )
    session.add(user)
    await session.commit()
    await session.refresh(user)
    return {"user": user_dict(user)}


@app.post("/login", tags=["Auth"])
async def login(payload: LoginRequest, session: SessionDep):
    token = await login_user(payload.email, payload.password, session)
    return {"token": token}


@app.get("/rooms/list", tags=["Rooms"])
async def rooms_list(_: UserDep, session: SessionDep):
    rooms = list((await session.scalars(select(Room).order_by(Room.created_at.desc()))).all())
    return {"rooms": [room_dict(r) for r in rooms]}


@app.post("/rooms/create", status_code=201, tags=["Rooms"])
async def create_room(payload: RoomCreateRequest, user: UserDep, session: SessionDep):
    require_role(user, "admin")
    if not payload.name.strip():
        raise api_error(400, "INVALID_REQUEST", "name is required")

    room = Room(
        name=payload.name.strip(),
        description=payload.description,
        capacity=payload.capacity,
    )
    session.add(room)
    await session.commit()
    await session.refresh(room)
    return {"room": room_dict(room)}


@app.post("/rooms/{roomId}/schedule/create", status_code=201, tags=["Schedules"])
async def create_schedule(
    roomId: uuid.UUID,
    payload: ScheduleCreateRequest,
    user: UserDep,
    session: SessionDep,
):
    require_role(user, "admin")

    room = await session.get(Room, roomId)
    if room is None:
        raise api_error(404, "ROOM_NOT_FOUND", "room not found")

    if payload.roomId and payload.roomId != roomId:
        raise api_error(400, "INVALID_REQUEST", "roomId does not match path")

    existing = await session.scalar(select(Schedule).where(Schedule.room_id == roomId))
    if existing:
        raise api_error(
            409,
            "SCHEDULE_EXISTS",
            "schedule for this room already exists and cannot be changed",
        )

    try:
        days = normalize_days(payload.daysOfWeek)
        start_time = parse_hhmm(payload.startTime)
        end_time = parse_hhmm(payload.endTime)
    except ValueError as exc:
        raise api_error(400, "INVALID_REQUEST", str(exc)) from exc

    if start_time >= end_time:
        raise api_error(400, "INVALID_REQUEST", "startTime must be earlier than endTime")

    schedule = Schedule(
        room_id=roomId,
        days_of_week=",".join(str(d) for d in days),
        start_time=start_time,
        end_time=end_time,
    )
    session.add(schedule)
    await session.commit()
    await session.refresh(schedule)

    return {
        "schedule": {
            "id": str(schedule.id),
            "roomId": str(schedule.room_id),
            "daysOfWeek": days,
            "startTime": schedule.start_time.strftime("%H:%M"),
            "endTime": schedule.end_time.strftime("%H:%M"),
        }
    }


@app.get("/rooms/{roomId}/slots/list", tags=["Slots"])
async def slots_list(
    roomId: uuid.UUID,
    date_value: Annotated[date, Query(alias="date")],
    _: UserDep,
    session: SessionDep,
):
    room = await session.get(Room, roomId)
    if room is None:
        raise api_error(404, "ROOM_NOT_FOUND", "room not found")

    schedule = await session.scalar(select(Schedule).where(Schedule.room_id == roomId))
    if schedule is None:
        return {"slots": []}

    await ensure_slots_for_date(
        session=session,
        room_id=roomId,
        schedule=schedule,
        target_date=date_value,
    )
    slots = await list_free_slots(session=session, room_id=roomId, target_date=date_value)
    return {"slots": [slot_dict(s) for s in slots]}


@app.post("/bookings/create", status_code=201, tags=["Bookings"])
async def create_booking(payload: BookingCreateRequest, user: UserDep, session: SessionDep):
    require_role(user, "user")

    slot = await session.get(Slot, payload.slotId)
    if slot is None:
        raise api_error(404, "SLOT_NOT_FOUND", "slot not found")

    now = datetime.now(UTC)
    if to_utc(slot.start) < now:
        raise api_error(400, "INVALID_REQUEST", "cannot book slot in the past")

    existing_active = await session.scalar(
        select(Booking).where(and_(Booking.slot_id == slot.id, Booking.status == "active"))
    )
    if existing_active:
        raise api_error(409, "SLOT_ALREADY_BOOKED", "slot is already booked")

    conference_link = None
    if payload.createConferenceLink:
        conference_link = f"https://conference.local/{uuid.uuid4()}"

    booking = Booking(
        slot_id=slot.id,
        user_id=user.id,
        status="active",
        conference_link=conference_link,
    )
    session.add(booking)
    await session.commit()
    await session.refresh(booking)
    return {"booking": booking_dict(booking)}


@app.get("/bookings/list", tags=["Bookings"])
async def bookings_list(
    user: UserDep,
    session: SessionDep,
    page: int = Query(default=1, ge=1),
    page_size: int = Query(default=20, alias="pageSize", ge=1, le=100),
):
    require_role(user, "admin")

    total = await session.scalar(select(func.count(Booking.id)))
    stmt = (
        select(Booking)
        .order_by(Booking.created_at.desc())
        .offset((page - 1) * page_size)
        .limit(page_size)
    )
    bookings = list((await session.scalars(stmt)).all())

    return {
        "bookings": [booking_dict(b) for b in bookings],
        "pagination": {"page": page, "pageSize": page_size, "total": total or 0},
    }


@app.get("/bookings/my", tags=["Bookings"])
async def my_bookings(user: UserDep, session: SessionDep):
    require_role(user, "user")

    now = datetime.now(UTC)
    stmt = (
        select(Booking)
        .join(Slot, Slot.id == Booking.slot_id)
        .where(and_(Booking.user_id == user.id, Slot.start >= now))
        .order_by(Slot.start.asc())
    )
    bookings = list((await session.scalars(stmt)).all())
    return {"bookings": [booking_dict(b) for b in bookings]}


@app.post("/bookings/{bookingId}/cancel", tags=["Bookings"])
async def cancel_booking(bookingId: uuid.UUID, user: UserDep, session: SessionDep):
    require_role(user, "user")

    booking = await session.get(Booking, bookingId)
    if booking is None:
        raise api_error(404, "BOOKING_NOT_FOUND", "booking not found")

    if booking.user_id != user.id:
        raise api_error(403, "FORBIDDEN", "cannot cancel another user's booking")

    if booking.status != "cancelled":
        booking.status = "cancelled"
        await session.commit()
        await session.refresh(booking)

    return {"booking": booking_dict(booking)}


if __name__ == "__main__":
    uvicorn.run("app.main:app", port=8080, reload=True)