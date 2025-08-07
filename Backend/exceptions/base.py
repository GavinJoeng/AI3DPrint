class BaseAppException(Exception):
    def __init__(self, message="Internal Error", code=500, error_type="SYSTEM", detail=None):
        super().__init__(message)
        self.code = code
        self.error_type = error_type
        self.detail = detail

    def to_dict(self):
        return {
            "error": self.error_type,
            "message": str(self),
            "code": self.code,
            "detail": self.detail
        }
    