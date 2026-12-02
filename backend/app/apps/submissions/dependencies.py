from typing import Annotated

from fastapi import Depends, Request

from app.apps.submissions.repository import SubmissionRepository
from app.apps.submissions.service import SubmissionService
from app.core.rate_limit import client_key
from app.db.session import DatabaseSession


def get_submission_service(session: DatabaseSession) -> SubmissionService:
    return SubmissionService(SubmissionRepository(session))


def limit_submissions(request: Request) -> None:
    request.app.state.submission_limiter.check(client_key(request))


Submissions = Annotated[SubmissionService, Depends(get_submission_service)]
