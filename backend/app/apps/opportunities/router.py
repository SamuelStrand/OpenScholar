from typing import Annotated

from fastapi import APIRouter, Path, Query

from app.apps.opportunities.dependencies import Opportunities
from app.apps.opportunities.schemas import (
    CatalogQuery,
    CatalogStats,
    CategoryOption,
    FilterOptions,
    OpportunityDetails,
    OpportunitySummary,
)
from app.core.schemas import ErrorResponse
from app.shared.pagination import Page

router = APIRouter(tags=["opportunities"])
VALIDATION = {422: {"model": ErrorResponse, "description": "Invalid catalog query"}}


@router.get("/opportunities", responses=VALIDATION)
async def catalog(
    query: Annotated[CatalogQuery, Query()], service: Opportunities
) -> Page[OpportunitySummary]:
    return await service.catalog(query)


@router.get(
    "/opportunities/{slug}",
    responses={
        404: {"model": ErrorResponse, "description": "Opportunity could not be found"},
        **VALIDATION,
    },
)
async def details(
    slug: Annotated[str, Path(min_length=1, max_length=160, pattern=r"^[a-z0-9]+(-[a-z0-9]+)*$")],
    service: Opportunities,
) -> OpportunityDetails:
    return await service.details(slug)


@router.get("/categories")
async def categories(service: Opportunities) -> list[CategoryOption]:
    return service.categories()


@router.get("/filters")
async def filters(service: Opportunities) -> FilterOptions:
    return await service.filters()


@router.get("/stats")
async def stats(service: Opportunities) -> CatalogStats:
    return await service.stats()
