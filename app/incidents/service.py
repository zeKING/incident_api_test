from fastapi import HTTPException
from sqlalchemy import and_

from app.incidents.models import IncidentStatus, Incident
from app.repository.tools import get_paginated_data


class IncidentService:
    @staticmethod
    async def get_incidents(page: int, limit: int, status: IncidentStatus | None):
        filter_array = []
        if status is not None:
            filter_array.append(Incident.status == status)

        return await get_paginated_data(Incident, page, limit, filter=and_(*filter_array),
                                        order_by=[Incident.id.desc()])

    @staticmethod
    async def create_incident(data: dict):
        return await Incident.create(**data)

    @staticmethod
    async def make_incident_in_progress(incident_id: int):
        incident = await Incident.find_by_id_or_fail(record_id=incident_id)
        if incident.status != IncidentStatus.NEW:
            raise HTTPException(status_code=400, detail="Incident is not new")

        return await Incident.update(record_id=incident_id, status=IncidentStatus.IN_PROGRESS)

    @staticmethod
    async def make_incident_completed(incident_id: int):
        incident = await Incident.find_by_id_or_fail(record_id=incident_id)
        if incident.status != IncidentStatus.IN_PROGRESS:
            raise HTTPException(status_code=400, detail="Incident is not in progress")

        return await Incident.update(record_id=incident_id, status=IncidentStatus.COMPLETED)
