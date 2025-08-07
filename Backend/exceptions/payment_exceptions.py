from .base import BaseAppException

class PaymentGatewayError(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="支付閘道錯誤",
            code=502,
            error_type="PAYMENT_GATEWAY_ERROR",
            detail=detail
        )

class OrderCreationFailed(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="訂單建立失敗",
            code=500,
            error_type="ORDER_CREATION_ERROR",
            detail=detail
        )

class PaymentStatusMismatch(BaseAppException):
    def __init__(self, detail=None):
        super().__init__(
            message="支付狀態與訂單不一致",
            code=409,
            error_type="PAYMENT_STATUS_MISMATCH",
            detail=detail
        )