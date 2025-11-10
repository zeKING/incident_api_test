from fastapi import FastAPI
from fastapi.middleware.cors import CORSMiddleware

from app.users.auth_router import router as router_auth
from app.users.router import router as router_user


app = FastAPI()

app.include_router(router_auth)
app.include_router(router_user)

# we don't need to use media files yet
# app.mount('/media', StaticFiles(directory='media'), name='media')

# we don't have specific origins to set
origins = [
    "*"
]

app.add_middleware(
    CORSMiddleware,
    allow_origins=origins,
    allow_credentials=True,
    allow_methods=["*"],
    allow_headers=["*"],
)

from app.incidents.router import router as router_incidents
app.include_router(router_incidents)
