from starlette.requests import Request

from app.users.dependencies import get_current_user
from app.users.exceptions import TokenAbsentException, IncorrectEmailOrPasswordException
from app.users.auth_service import AuthService
from app.users.models import User

from app.users.schemas import SUserToken, SUserLogin, SUserLoginResponse, SUserRegister
from fastapi import APIRouter, Response, Depends, BackgroundTasks

from app.users.service import UsersService

router = APIRouter(prefix="/auth", tags=["Authentication"])


@router.post("/signup", response_model=SUserLoginResponse, summary="Sign up")
async def signup(data: SUserRegister, response: Response):

    user = await UsersService.signup(data.dict())

    access_token = AuthService.create_access_token(user.id)
    refresh_token = AuthService.create_refresh_token(user.id)

    response.set_cookie('access_token', access_token)
    response.set_cookie('refresh_token', refresh_token, httponly=True, secure=True)

    return {'access_token': access_token, 'refresh_token': refresh_token, 'user': user}


@router.post("/login", response_model=SUserLoginResponse)
async def login(data: SUserLogin, response: Response):
    user = await AuthService.authenticate_user(data.email, data.password)
    if user is None:
        raise IncorrectEmailOrPasswordException
    access_token = AuthService.create_access_token(user.id)
    refresh_token = AuthService.create_refresh_token(user.id)

    response.set_cookie('access_token', access_token)
    response.set_cookie('refresh_token', refresh_token, httponly=True, secure=True)

    return {'access_token': access_token, 'refresh_token': refresh_token, 'user': user}


@router.post("/refresh", response_model=SUserToken)
async def refresh_access_token(request: Request, response: Response):
    refresh_token = request.cookies.get('refresh_token')
    if refresh_token is None:
        raise TokenAbsentException

    access_token = AuthService.refresh_access_token(refresh_token)
    response.set_cookie('access_token', access_token)

    return {"access_token": access_token}


@router.post("/logout")
async def logout(response: Response, user: User = Depends(get_current_user)):
    response.delete_cookie("access_token")
    response.delete_cookie("refresh_token")
    return {"detail": "success"}
