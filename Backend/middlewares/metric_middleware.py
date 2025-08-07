import time
from functools import wraps
from flask import request, g
from services.metric_service import MetricService
from utils.logger import logger


def record_api_metrics(f):
    """記錄API請求指標的裝飾器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        start_time = time.time()
        
        # 獲取用戶ID（如果已認證）
        user_id = None
        if hasattr(g, 'user') and g.user:
            user_id = g.user.id
        
        try:
            # 執行原始函數
            response = f(*args, **kwargs)
            
            # 計算響應時間
            response_time = (time.time() - start_time) * 1000  # 轉換為毫秒
            
            # 獲取響應狀態碼
            status_code = response[1] if isinstance(response, tuple) else 200
            
            # 記錄API請求指標
            MetricService.record_api_request(
                endpoint=request.endpoint,
                method=request.method,
                response_time=response_time,
                status_code=status_code,
                user_id=user_id
            )
            
            return response
            
        except Exception as e:
            # 計算響應時間
            response_time = (time.time() - start_time) * 1000
            
            # 記錄錯誤API請求指標
            MetricService.record_api_request(
                endpoint=request.endpoint,
                method=request.method,
                response_time=response_time,
                status_code=500,
                user_id=user_id
            )
            
            # 重新拋出異常
            raise e
    
    return decorated_function


def record_user_activity(activity_type):
    """記錄用戶活動的裝飾器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # 獲取用戶ID（如果已認證）
            user_id = None
            if hasattr(g, 'user') and g.user:
                user_id = g.user.id
            
            # 執行原始函數
            response = f(*args, **kwargs)
            
            # 記錄用戶活動指標
            if user_id:
                MetricService.record_user_activity(
                    user_id=user_id,
                    activity_type=activity_type,
                    metadata={
                        'endpoint': request.endpoint,
                        'method': request.method,
                        'ip': request.remote_addr
                    }
                )
            
            return response
        
        return decorated_function
    return decorator


def record_task_processing_metrics(task_id, stage):
    """記錄任務處理指標的裝飾器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            start_time = time.time()
            
            try:
                # 執行原始函數
                response = f(*args, **kwargs)
                
                # 計算處理時間
                duration = (time.time() - start_time) * 1000  # 轉換為毫秒
                
                # 記錄任務處理指標
                MetricService.record_task_processing(
                    task_id=task_id,
                    stage=stage,
                    duration=duration,
                    success=True
                )
                
                return response
                
            except Exception as e:
                # 計算處理時間
                duration = (time.time() - start_time) * 1000
                
                # 記錄失敗的任務處理指標
                MetricService.record_task_processing(
                    task_id=task_id,
                    stage=stage,
                    duration=duration,
                    success=False,
                    error_message=str(e)
                )
                
                # 重新拋出異常
                raise e
        
        return decorated_function
    return decorator 