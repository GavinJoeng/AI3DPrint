from .base import BaseAppException

class UserNotFoundException(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="User not found",
            code=404,
            error_type="USER_NOT_FOUND",
            detail=detail
        )

class InvalidTokenException(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="Invalid token",
            code=401,
            error_type="AUTH_ERROR",
            detail=detail
        )