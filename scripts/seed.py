import requests
import sys

BASE = "http://localhost:8080"


def main():
    print("getting admin token")
    resp = requests.post(f"{BASE}/dummyLogin", json={"role": "admin"})
    resp.raise_for_status()
    admin_token = resp.json()["token"]
    headers = {"Authorization": f"Bearer {admin_token}"}

    rooms_data = [
        {"name": "Переговорка А", "description": "Маленькая комната на 4 человека", "capacity": 4},
        {"name": "Переговорка Б", "description": "Средняя комната на 8 человек", "capacity": 8},
        {"name": "Переговорка В", "description": "Большой зал на 20 человек", "capacity": 20},
    ]

    room_ids = []
    for room_data in rooms_data:
        resp = requests.post(f"{BASE}/rooms/create", headers=headers, json=room_data)
        resp.raise_for_status()
        room_id = resp.json()["room"]["id"]
        room_ids.append(room_id)
        print(f"  created room: {room_data['name']} ({room_id})")

    for room_id in room_ids:
        schedule = {
            "daysOfWeek": [1, 2, 3, 4, 5],
            "startTime": "09:00",
            "endTime": "18:00",
        }
        resp = requests.post(
            f"{BASE}/rooms/{room_id}/schedule/create",
            headers=headers,
            json=schedule,
        )
        if resp.status_code == 201:
            print(f"  schedule created for {room_id}")
        elif resp.status_code == 409:
            print(f"  schedule already exists for {room_id}")
        else:
            resp.raise_for_status()

    print("seed done!")


if __name__ == "__main__":
    main()
