import asyncio
import os

from app.config import settings
from app.users.auth_service import AuthService
from app.users.models import User, Role


async def main():

    await User.get_or_create(filter=User.email == settings.SUPERUSER_EMAIL,
                             email=settings.SUPERUSER_EMAIL,
                             password=AuthService.get_hashed_password(settings.SUPERUSER_PASSWORD),
                             first_name="Admin",
                             last_name="Admin",
                             role=Role.ADMIN
                             )

    # os.makedirs('media', exist_ok=True)

if __name__ == "__main__":
    asyncio.run(main())
