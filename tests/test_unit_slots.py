import uuid
from datetime import UTC, datetime

import pytest

from app.slots import make_slot_id, normalize_days, parse_hhmm


def test_sort_days():
    assert normalize_days([5, 1, 5, 3]) == [1, 3, 5]


def test_valid_days():
    with pytest.raises(ValueError):
        normalize_days([0, 2])


def test_parse_vaild_time():
    assert parse_hhmm("09:30").hour == 9
    with pytest.raises(ValueError):
        parse_hhmm("24:11")


def test_make_slot_id_is_stable():
    sample_room_id = uuid.UUID("00000000-0000-0000-0000-000000000123")
    start = datetime(2026, 1, 1, 10, 0, tzinfo=UTC)
    end = datetime(2026, 1, 1, 10, 30, tzinfo=UTC)
    slot_a = make_slot_id(sample_room_id, start, end)
    slot_b = make_slot_id(sample_room_id, start, end)
    assert slot_a == slot_b

