import uuid
from app.auth import create_token, decode_token


def test_jwt_round_trip():
    user_id = str(uuid.uuid4())
    token = create_token(user_id, "user")
    payload = decode_token(token)

    assert payload["user_id"] == user_id
    assert payload["role"] == "user"