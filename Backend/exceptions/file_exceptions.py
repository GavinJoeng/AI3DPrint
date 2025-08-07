from .base import BaseAppException

class InvalidFileType(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="圖片類型錯誤",
            code=400,
            error_type="INVALID_FILE_TYPE",
            detail=detail
        )

class FileTooLarge(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="圖片過大",
            code=413,
            error_type="FILE_TOO_LARGE",
            detail=detail
        )