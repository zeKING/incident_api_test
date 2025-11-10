from fastapi import HTTPException, BackgroundTasks

from app.users.auth_service import AuthService
from app.exceptions import RecordAlreadyExistsException


from app.users.models import User


class UsersService:

    @staticmethod
    async def signup(data: dict) -> User:
        email = data.pop('email')
        existing_user = await User.find_one_or_none(User.email == email)
        if existing_user:
            raise HTTPException(status_code=409, detail='User with this email already exists')

        hashed_password = AuthService.get_hashed_password(data.pop('password'))

        user = await User.create(email=email,
                                 password=hashed_password,
                                 **data)

        return user

    @staticmethod
    async def update_current_user(user, data) -> User:
        return await User.update(record_id=user.id, **data)

    @staticmethod
    async def create_user(data: dict) -> User:

        existing_user = await User.find_one_or_none(filter=User.email == data['email'])

        if existing_user is not None:
            raise RecordAlreadyExistsException

        password = data.pop('password')
        hashed_password = AuthService.get_hashed_password(password)
        user = await User.create(**data, password=hashed_password)

        return user

    @staticmethod
    async def update_user(user_id: int, data: dict, user: User) -> User:
        if user_id == user.id:
            data.pop('role', None)
            user = await User.update(record_id=user_id, **data)

        return user
