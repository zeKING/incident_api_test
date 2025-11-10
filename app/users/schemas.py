import datetime
from typing import List

from pydantic import BaseModel

from app.repository.schemas import SBasePaginatedResponse
from app.users.models import Role


class SCurrentUser(BaseModel):
    id: int
    email: str | None

    first_name: str
    last_name: str

    role: Role

    created_at: datetime.datetime
    updated_at: datetime.datetime

    class Config:
        from_attributes = True


class SUpdateCurrentUser(BaseModel):
    first_name: str = None
    last_name: str = None


class SUserToken(BaseModel):
    access_token: str


class SUserLogin(BaseModel):
    email: str
    password: str


class SUserRegister(BaseModel):
    email: str
    password: str

    first_name: str
    last_name: str


class SUserLoginResponse(BaseModel):
    access_token: str
    refresh_token: str
    user: SCurrentUser


class SUser(BaseModel):
    id: int
    email: str | None

    first_name: str | None
    last_name: str | None

    role: str

    created_at: datetime.datetime
    updated_at: datetime.datetime


class SUserPaginated(SBasePaginatedResponse):
    data: List[SUser]


class SUserUpdate(BaseModel):

    first_name: str | None = None
    last_name: str | None = None

    role: Role | None = None

