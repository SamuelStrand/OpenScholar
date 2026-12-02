class ApplicationError(Exception):
    def __init__(self, code: str, message: str) -> None:
        self.code = code
        self.message = message
        super().__init__(message)


class NotFoundError(ApplicationError):
    pass


class ConflictError(ApplicationError):
    pass


class BusinessValidationError(ApplicationError):
    pass


class InvalidStateError(ConflictError):
    pass
