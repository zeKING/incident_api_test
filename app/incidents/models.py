import datetime
import enum

from sqlalchemy import Column, Integer, Text, Enum, DateTime, String
from sqlalchemy.orm import Mapped

from app.repository.base import Base


class IncidentStatus(enum.Enum):
    NEW = 'new'
    IN_PROGRESS = 'in_progress'
    COMPLETED = 'completed'


class IncidentSource(enum.Enum):
    OPERATOR = 'operator'
    MONITORING = 'monitoring'
    PARTNER = 'partner'


class Incident(Base):
    __tablename__ = 'incidents'

    id: Mapped[int] = Column(Integer, primary_key=True)
    text = Column(Text, nullable=False)
    status = Column(Enum(IncidentStatus), nullable=False, default=IncidentStatus.NEW)
    source = Column(Enum(IncidentSource), nullable=False)
    created_at = Column(DateTime, default=datetime.datetime.utcnow)


#     op.execute('DROP TYPE IF EXISTS role')