import datetime
from typing import List

from pydantic import BaseModel

from app.incidents.models import IncidentSource


class SIncident(BaseModel):
    id: int
    text: str
    status: str
    source: str
    created_at: datetime.datetime


class SIncidentPaginated(BaseModel):
    data: List[SIncident]


class SIncidentCreate(BaseModel):
    text: str
    source: IncidentSource
