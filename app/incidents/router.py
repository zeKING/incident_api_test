from fastapi import APIRouter

from app.incidents.models import IncidentStatus
from app.incidents.schemas import SIncident, SIncidentCreate, SIncidentPaginated
from app.incidents.service import IncidentService

router = APIRouter(prefix="/incidents", tags=["Incidents"])


@router.get('', response_model=SIncidentPaginated)
async def get_incidents(page: int = 1, limit: int = 10, status: IncidentStatus = None):
    return await IncidentService.get_incidents(page, limit, status)


@router.post('', response_model=SIncident)
async def create_incident(data: SIncidentCreate):
    return await IncidentService.create_incident(data.dict())


@router.post('/start/{incident_id}', response_model=SIncident, description='make incident in progress')
async def start_processing_incident(incident_id: int):
    return await IncidentService.make_incident_in_progress(incident_id)


@router.post('/complete/{incident_id}', response_model=SIncident, description='make incident completed')
async def complete_incident(incident_id: int):
    return await IncidentService.make_incident_completed(incident_id)
