import os

DATABASE_URL = os.getenv(
    "DATABASE_URL",
    "postgresql+asyncpg://avito:ESXdcr6fvt7GB7ft6vV7b8ecr@localhost:5432/avito",
)

JWT_SECRET = os.getenv("JWT_SECRET", "very-secret-for-test-task")
JWT_ALGORITHM = "HS256"

ADMIN_DUMMY_ID = "00000000-0000-0000-0000-000000000001"
USER_DUMMY_ID = "00000000-0000-0000-0000-000000000002"
