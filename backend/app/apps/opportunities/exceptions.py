from app.core.exceptions import InvalidStateError, NotFoundError


class OpportunityNotFound(NotFoundError):
    def __init__(self) -> None:
        super().__init__("opportunity_not_found", "The requested opportunity does not exist.")


class DemoCannotBeVerified(InvalidStateError):
    def __init__(self) -> None:
        super().__init__("demo_not_verifiable", "Demo opportunities cannot be marked verified.")
