from .base import BaseAppException

class ModelGenerationFailed(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="AI 模型生成失敗",
            code=500,
            error_type="MODEL_GENERATION_ERROR",
            detail=detail
        )

class InvalidInputImage(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="輸入圖片格式或內容無效",
            code=400,
            error_type="INVALID_IMAGE_INPUT",
            detail=detail
        )