import traceback
from functools import wraps
from flask import request, g
from services.exception_service import ExceptionService
from utils.logger import logger


def catch_exceptions(f):
    """捕獲異常的裝飾器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        try:
            return f(*args, **kwargs)
        except Exception as e:
            # 獲取用戶ID
            user_id = None
            if hasattr(g, 'user') and g.user:
                user_id = g.user.id
            
            # 記錄異常
            ExceptionService.log_api_exception(
                exception=e,
                request=request,
                user_id=user_id,
                severity='high' if isinstance(e, (SystemError, OSError)) else 'medium'
            )
            
            # 重新拋出異常，讓Flask處理
            raise e
    
    return decorated_function


def catch_task_exceptions(task_id, stage):
    """捕獲任務異常的裝飾器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                return f(*args, **kwargs)
            except Exception as e:
                # 記錄任務異常
                ExceptionService.log_task_exception(
                    exception=e,
                    task_id=task_id,
                    stage=stage,
                    severity='high' if isinstance(e, (SystemError, OSError)) else 'medium'
                )
                
                # 重新拋出異常
                raise e
        
        return decorated_function
    return decorator


def catch_system_exceptions(component):
    """捕獲系統異常的裝飾器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                return f(*args, **kwargs)
            except Exception as e:
                # 記錄系統異常
                ExceptionService.log_system_exception(
                    exception=e,
                    component=component,
                    severity='critical' if isinstance(e, (SystemError, OSError)) else 'high'
                )
                
                # 重新拋出異常
                raise e
        
        return decorated_function
    return decorator


def monitor_performance(threshold_ms=1000):
    """監控性能的裝飾器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            import time
            start_time = time.time()
            
            try:
                result = f(*args, **kwargs)
                
                # 計算執行時間
                execution_time = (time.time() - start_time) * 1000
                
                # 如果執行時間超過閾值，記錄警告
                if execution_time > threshold_ms:
                    logger.warning(f"性能警告: {f.__name__} 執行時間 {execution_time:.2f}ms 超過閾值 {threshold_ms}ms")
                    
                    # 記錄性能異常
                    ExceptionService.log_exception(
                        exception=Exception(f"性能超時: {execution_time:.2f}ms"),
                        severity='medium',
                        metadata={
                            'function': f.__name__,
                            'execution_time': execution_time,
                            'threshold': threshold_ms
                        },
                        tags=['performance', 'timeout']
                    )
                
                return result
                
            except Exception as e:
                # 計算執行時間
                execution_time = (time.time() - start_time) * 1000
                
                # 記錄異常和執行時間
                ExceptionService.log_exception(
                    exception=e,
                    severity='high',
                    metadata={
                        'function': f.__name__,
                        'execution_time': execution_time,
                        'threshold': threshold_ms
                    },
                    tags=['performance', 'error']
                )
                
                raise e
        
        return decorated_function
    return decorator


def validate_input(required_fields=None, optional_fields=None):
    """驗證輸入的裝飾器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            try:
                # 獲取請求數據
                if request.is_json:
                    data = request.get_json() or {}
                else:
                    data = request.form.to_dict()
                
                # 驗證必需字段
                if required_fields:
                    missing_fields = []
                    for field in required_fields:
                        if field not in data or data[field] is None or data[field] == '':
                            missing_fields.append(field)
                    
                    if missing_fields:
                        raise ValueError(f"缺少必需字段: {', '.join(missing_fields)}")
                
                # 驗證可選字段的類型
                if optional_fields:
                    for field, field_type in optional_fields.items():
                        if field in data and data[field] is not None:
                            try:
                                if field_type == 'int':
                                    data[field] = int(data[field])
                                elif field_type == 'float':
                                    data[field] = float(data[field])
                                elif field_type == 'bool':
                                    if isinstance(data[field], str):
                                        data[field] = data[field].lower() in ('true', '1', 'yes')
                            except (ValueError, TypeError):
                                raise ValueError(f"字段 {field} 類型錯誤，期望 {field_type}")
                
                return f(*args, **kwargs)
                
            except ValueError as e:
                # 記錄輸入驗證錯誤
                ExceptionService.log_exception(
                    exception=e,
                    severity='low',
                    request_info={
                        'method': request.method,
                        'url': request.url,
                        'ip': request.remote_addr,
                        'user_agent': request.headers.get('User-Agent')
                    },
                    tags=['validation', 'input']
                )
                
                return {'error': str(e)}, 400
                
            except Exception as e:
                # 記錄其他異常
                ExceptionService.log_exception(
                    exception=e,
                    severity='medium',
                    request_info={
                        'method': request.method,
                        'url': request.url,
                        'ip': request.remote_addr,
                        'user_agent': request.headers.get('User-Agent')
                    },
                    tags=['validation', 'error']
                )
                
                raise e
        
        return decorated_function
    return decorator


def rate_limit_exceptions(max_exceptions=10, window_seconds=60):
    """限制異常頻率的裝飾器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            import time
            from collections import defaultdict
            
            # 簡單的內存緩存（實際應用中應使用Redis）
            if not hasattr(rate_limit_exceptions, '_exception_counts'):
                rate_limit_exceptions._exception_counts = defaultdict(list)
            
            current_time = time.time()
            function_key = f.__name__
            
            # 清理過期的異常記錄
            rate_limit_exceptions._exception_counts[function_key] = [
                t for t in rate_limit_exceptions._exception_counts[function_key]
                if current_time - t < window_seconds
            ]
            
            # 檢查異常頻率
            if len(rate_limit_exceptions._exception_counts[function_key]) >= max_exceptions:
                logger.warning(f"異常頻率過高: {function_key} 在 {window_seconds} 秒內發生 {max_exceptions} 次異常")
                
                # 記錄頻率限制異常
                ExceptionService.log_exception(
                    exception=Exception(f"異常頻率過高: {max_exceptions} 次/{window_seconds}秒"),
                    severity='high',
                    metadata={
                        'function': function_key,
                        'exception_count': len(rate_limit_exceptions._exception_counts[function_key]),
                        'max_exceptions': max_exceptions,
                        'window_seconds': window_seconds
                    },
                    tags=['rate_limit', 'exception']
                )
                
                return {'error': '服務暫時不可用，請稍後再試'}, 503
            
            try:
                return f(*args, **kwargs)
            except Exception as e:
                # 記錄異常時間
                rate_limit_exceptions._exception_counts[function_key].append(current_time)
                
                # 記錄異常
                ExceptionService.log_exception(
                    exception=e,
                    severity='medium',
                    metadata={
                        'function': function_key,
                        'exception_count': len(rate_limit_exceptions._exception_counts[function_key])
                    },
                    tags=['rate_limit', 'error']
                )
                
                raise e
        
        return decorated_function
    return decorator 