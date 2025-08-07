from .base import BaseAppException

class InvalidPipelineState(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="任務流程狀態無效",
            code=400,
            error_type="INVALID_PIPELINE_STATE",
            detail=detail
        )

class StateTransitionFailed(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="任務狀態流轉失敗",
            code=500,
            error_type="STATE_TRANSITION_ERROR",
            detail=detail
        )

class RetryLimitExceeded(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="任務重試次數超過限制",
            code=429,
            error_type="RETRY_LIMIT_EXCEEDED",
            detail=detail
        )
class TaskNotFoundException(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="找不到對應的任務",
            code=404,
            error_type="TASK_NOT_FOUND",
            detail=detail
        )

class TaskDatabaseException(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="資料庫操作錯誤",
            code=500,
            error_type="TASK_DATABASE_ERROR",
            detail=detail
        )