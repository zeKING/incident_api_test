from app.repository.tools import get_paginated_data

from app.users.dependencies import get_current_user, allow_roles
from app.users.models import User, Role
from app.users.schemas import SCurrentUser, SUser, SUserUpdate, SUserPaginated
from fastapi import APIRouter, Depends

from app.users.service import UsersService

router = APIRouter(prefix="/users", tags=["Users"])


@router.get("/me", response_model=SCurrentUser, summary="Get current user")
async def current_user(user: User = Depends(get_current_user)):
    return user


@router.get('', response_model=SUserPaginated, summary="Get list of users",
            description='This request is for admin')
@allow_roles(Role.ADMIN)
async def get_users_list(page: int = 1, limit: int = 10, user: User = Depends(get_current_user)):

    return await get_paginated_data(User, page, limit, order_by=[User.first_name])


@router.get('/{user_id}', response_model=SUser, summary='Get user data by id',
            description='This request is for admin')
@allow_roles(Role.ADMIN)
async def get_user(user_id: int, user: User = Depends(get_current_user)):
    return await User.find_by_id_or_fail(record_id=user_id)


@router.patch('/{user_id}', response_model=SUser, summary='Update user data by id',
              description='This request is for admin')
@allow_roles(Role.ADMIN)
async def update_user(user_id: int, data: SUserUpdate, user: User = Depends(get_current_user)):
    return await UsersService.update_user(user_id, data.dict(exclude_unset=True), user)
