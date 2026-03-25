import uuid
from datetime import UTC, date, datetime, time, timedelta

from sqlalchemy import and_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app.models import Booking, Schedule, Slot

SLOT_SIZE_MINUTES = 30


def parse_hhmm(value: str) -> time:
    try:
        hour_str, minute_str = value.split(":")
        hour = int(hour_str)
        minute = int(minute_str)
    except Exception as exc:
        raise ValueError("startTime and endTime must be in HH:MM format") from exc

    if hour < 0 or hour > 23 or minute < 0 or minute > 59:
        raise ValueError("time components out of bounds")
    return time(hour=hour, minute=minute)


def normalize_days(days: list[int]) -> list[int]:
    unique_days = sorted(set(days))
    if not unique_days:
        raise ValueError("daysOfWeek cannot be empty")
    if any(day < 1 or day > 7 for day in unique_days):
        raise ValueError("daysOfWeek must be between 1 and 7")
    return unique_days


def make_slot_id(room_id: uuid.UUID, start: datetime, end: datetime) -> uuid.UUID:
    seed = f"{room_id}:{start.isoformat()}:{end.isoformat()}"
    return uuid.uuid5(uuid.NAMESPACE_URL, seed)


async def ensure_slots_for_date(
    *,
    session: AsyncSession,
    room_id: uuid.UUID,
    schedule: Schedule,
    target_date: date,
) -> None:
    weekday = target_date.isoweekday()
    if str(weekday) not in schedule.days_of_week.split(","):
        return

    start_dt = datetime.combine(target_date, schedule.start_time, tzinfo=UTC)
    end_dt = datetime.combine(target_date, schedule.end_time, tzinfo=UTC)

    current = start_dt
    while current + timedelta(minutes=SLOT_SIZE_MINUTES) <= end_dt:
        slot_end = current + timedelta(minutes=SLOT_SIZE_MINUTES)
        slot_id = make_slot_id(room_id, current, slot_end)

        existing = await session.get(Slot, slot_id)
        if existing is None:
            session.add(
                Slot(
                    id=slot_id,
                    room_id=room_id,
                    start=current,
                    end=slot_end,
                )
            )

        current = slot_end

    await session.commit()


async def list_free_slots(
    *,
    session: AsyncSession,
    room_id: uuid.UUID,
    target_date: date,
) -> list[Slot]:
    day_start = datetime.combine(target_date, time(0, 0), tzinfo=UTC)
    day_end = day_start + timedelta(days=1)

    stmt = (
        select(Slot)
        .where(
            and_(
                Slot.room_id == room_id,
                Slot.start >= day_start,
                Slot.start < day_end,
            )
        )
        .order_by(Slot.start.asc())
    )
    result = await session.scalars(stmt)
    slots = list(result.all())

    if not slots:
        return []

    slot_ids = [slot.id for slot in slots]

    active_bookings_stmt = select(Booking.slot_id).where(
        and_(
            Booking.slot_id.in_(slot_ids),
            Booking.status == "active",
        )
    )
    active_result = await session.scalars(active_bookings_stmt)
    active_slot_ids = set(active_result.all())

    return [slot for slot in slots if slot.id not in active_slot_ids]