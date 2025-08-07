from .base import BaseAppException

class PrinterUnavailable(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="列印設備不可用",
            code=503,
            error_type="PRINTER_UNAVAILABLE",
            detail=detail
        )

class STLExportFailed(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="STL 匯出失敗",
            code=500,
            error_type="STL_EXPORT_FAILED",
            detail=detail
        )

class PrintJobFailed(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="列印任務失敗",
            code=500,
            error_type="PRINT_JOB_FAILED",
            detail=detail
        )