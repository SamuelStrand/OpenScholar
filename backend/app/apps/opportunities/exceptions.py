from app.core.exceptions import NotFoundError


class OpportunityNotFound(NotFoundError):
    def __init__(self) -> None:
        super().__init__("opportunity_not_found", "The requested opportunity does not exist.")
