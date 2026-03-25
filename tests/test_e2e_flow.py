from datetime import UTC, datetime, timedelta


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}


async def test_e2e_create_room_schedule_booking(client, admin_token, user_token):
    room_resp = await client.post(
        "/rooms/create",
        headers=auth_header(admin_token),
        json={"name": "Room A", "description": "small", "capacity": 4},
    )
    assert room_resp.status_code == 201
    room_id = room_resp.json()["room"]["id"]

    tomorrow = (datetime.now(UTC) + timedelta(days=1)).date()
    dow = tomorrow.isoweekday()

    schedule_resp = await client.post(
        f"/rooms/{room_id}/schedule/create",
        headers=auth_header(admin_token),
        json={"daysOfWeek": [dow], "startTime": "10:00", "endTime": "11:00"},
    )
    assert schedule_resp.status_code == 201

    slots_resp = await client.get(
        f"/rooms/{room_id}/slots/list",
        headers=auth_header(user_token),
        params={"date": tomorrow.isoformat()},
    )
    assert slots_resp.status_code == 200
    slots = slots_resp.json()["slots"]
    assert len(slots) == 2

    booking_resp = await client.post(
        "/bookings/create",
        headers=auth_header(user_token),
        json={"slotId": slots[0]["id"], "createConferenceLink": True},
    )
    assert booking_resp.status_code == 201
    body = booking_resp.json()["booking"]
    assert body["status"] == "active"
    assert body["conferenceLink"].startswith("https://conference.local/")

