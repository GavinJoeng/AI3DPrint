# backend/exceptions/exception_handler.py

from flask import jsonify
from exceptions.base import BaseAppException
from utils.notifier import Notifier
import traceback
import logging

# 初始化 Notifier（可動態載入 webhook）
notifier = Notifier([
    "https://your_webhook_1",
    "https://your_webhook_2"
])

def register_error_handlers(app):

    @app.errorhandler(BaseAppException)
    def handle_app_exception(error):
        # 發送通知
        notifier.notify(str(error), error.to_dict())
        # 回傳 JSON 統一格式
        return jsonify(error.to_dict()), error.code

    @app.errorhandler(Exception)
    def handle_general_exception(error):
        logging.error(traceback.format_exc())
        wrapped = BaseAppException(
            message=str(error),
            code=500,
            error_type="SYSTEM_ERROR",
            detail=traceback.format_exc()
        )
        notifier.notify(str(error), wrapped.to_dict())
        return jsonify(wrapped.to_dict()), 500