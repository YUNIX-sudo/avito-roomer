from datetime import UTC, datetime, timedelta


def auth_header(token: str) -> dict:
    return {"Authorization": f"Bearer {token}"}



async def test_e2e_cancel_is_idempotent(client, admin_token, user_token):
    room_resp = await client.post(
        "/rooms/create",
        headers=auth_header(admin_token),
        json={"name": "Room B"},
    )
    room_id = room_resp.json()["room"]["id"]

    tomorrow = (datetime.now(UTC) + timedelta(days=1)).date()
    dow = tomorrow.isoweekday()

    await client.post(
        f"/rooms/{room_id}/schedule/create",
        headers=auth_header(admin_token),
        json={"daysOfWeek": [dow], "startTime": "09:00", "endTime": "09:30"},
    )

    slots_resp = await client.get(
        f"/rooms/{room_id}/slots/list",
        headers=auth_header(user_token),
        params={"date": tomorrow.isoformat()},
    )
    slot_id = slots_resp.json()["slots"][0]["id"]

    booking_resp = await client.post(
        "/bookings/create",
        headers=auth_header(user_token),
        json={"slotId": slot_id},
    )
    booking_id = booking_resp.json()["booking"]["id"]

    cancel_1 = await client.post(
        f"/bookings/{booking_id}/cancel",
        headers=auth_header(user_token),
    )
    assert cancel_1.status_code == 200
    assert cancel_1.json()["booking"]["status"] == "cancelled"

    cancel_2 = await client.post(
        f"/bookings/{booking_id}/cancel",
        headers=auth_header(user_token),
    )
    assert cancel_2.status_code == 200
    assert cancel_2.json()["booking"]["status"] == "cancelled"

