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


class RateLimitError(ApplicationError):
    def __init__(self, retry_after: int) -> None:
        super().__init__("rate_limited", "Too many requests. Try again later.")
        self.retry_after = retry_after
