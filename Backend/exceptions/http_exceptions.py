from .base import BaseAppException

class NotFoundException(BaseAppException):
    def __init__(self, detail="Resource not found"):
        super().__init__("Not Found", 404, "HTTP", detail)

class BadRequestException(BaseAppException):
    def __init__(self, detail="Bad request"):
        super().__init__("Bad Request", 400, "HTTP", detail)

class UnauthorizedException(BaseAppException):
    def __init__(self, detail="Unauthorized"):
        super().__init__("Unauthorized", 401, "HTTP", detail)

class InternalServerException(BaseAppException):
    def __init__(self, detail="Server error"):
        super().__init__("Internal Server Error", 500, "HTTP", detail)