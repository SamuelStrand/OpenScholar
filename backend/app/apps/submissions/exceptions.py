from app.core.exceptions import ConflictError, InvalidStateError, NotFoundError


class SubmissionNotFound(NotFoundError):
    def __init__(self) -> None:
        super().__init__("submission_not_found", "The submission does not exist.")


class SubmissionAlreadyReviewed(InvalidStateError):
    def __init__(self, status: str) -> None:
        super().__init__("submission_reviewed", f"The submission is already {status}.")


class SlugUnavailable(ConflictError):
    def __init__(self, slug: str) -> None:
        super().__init__("slug_unavailable", f"An opportunity already uses the slug '{slug}'.")
