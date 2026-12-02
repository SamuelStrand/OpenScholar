from typing import Annotated

from fastapi import APIRouter, Depends, Response

from app.apps.exports.schemas import LICENSE_URL, OpportunityExport
from app.apps.exports.service import ExportService
from app.apps.opportunities.dependencies import Opportunities

router = APIRouter(prefix="/export", tags=["exports"])


def get_export_service(opportunities: Opportunities) -> ExportService:
    return ExportService(opportunities)


Exports = Annotated[ExportService, Depends(get_export_service)]


def download_headers(export: OpportunityExport, extension: str) -> dict[str, str]:
    filename = f"openscholar-opportunities-{export.metadata.exported_at.date()}.{extension}"
    return {
        "Content-Disposition": f'attachment; filename="{filename}"',
        "Link": f'<{LICENSE_URL}>; rel="license"',
        "X-Export-Date": export.metadata.exported_at.isoformat(),
        "X-Record-Count": str(export.metadata.record_count),
        "Cache-Control": "no-store",
    }


@router.get("/json", response_model=OpportunityExport)
async def export_json(service: Exports) -> Response:
    """Download every published record with license, attribution and export metadata."""
    export = await service.snapshot()
    return Response(
        export.model_dump_json(indent=2),
        media_type="application/json",
        headers=download_headers(export, "json"),
    )


@router.get(
    "/csv",
    response_class=Response,
    responses={200: {"content": {"text/csv": {}}, "description": "UTF-8 CSV with a header row"}},
)
async def export_csv(service: Exports) -> Response:
    """Download published records as CSV. Formula-like cells are prefixed with an apostrophe.

    License and export date are sent in the Link and X-Export-Date headers.
    """
    export = await service.snapshot()
    return Response(
        "﻿" + service.to_csv(export),
        media_type="text/csv; charset=utf-8",
        headers=download_headers(export, "csv"),
    )
