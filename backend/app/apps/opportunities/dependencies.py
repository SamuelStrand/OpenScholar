from typing import Annotated

from fastapi import Depends

from app.apps.opportunities.repository import OpportunityRepository
from app.apps.opportunities.service import OpportunityService
from app.db.session import DatabaseSession


def get_opportunity_service(session: DatabaseSession) -> OpportunityService:
    return OpportunityService(OpportunityRepository(session))


Opportunities = Annotated[OpportunityService, Depends(get_opportunity_service)]
