from functools import wraps
from flask import request, jsonify
from models.user_model import User
from utils.logger import logger
import time
from collections import defaultdict

class RateLimiter:
    """API限流器"""
    def __init__(self, max_requests=100, window_seconds=60):
        self.max_requests = max_requests
        self.window_seconds = window_seconds
        self.requests = defaultdict(list)
    
    def is_allowed(self, key):
        """檢查是否允許請求"""
        now = time.time()
        # 清理過期的請求記錄
        self.requests[key] = [req_time for req_time in self.requests[key] 
                             if now - req_time < self.window_seconds]
        
        # 檢查請求次數
        if len(self.requests[key]) >= self.max_requests:
            return False
        
        # 記錄新請求
        self.requests[key].append(now)
        return True

# 全局限流器實例
rate_limiter = RateLimiter()

def require_auth(f):
    """JWT認證裝飾器（增強版）"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        auth_header = request.headers.get('Authorization')
        if not auth_header:
            logger.warning("API訪問失敗：缺少認證頭")
            return jsonify({'error': 'No authorization header'}), 401
        
        try:
            token = auth_header.split(' ')[1]  # Bearer <token>
            user = User.verify_token(token)
            if not user:
                logger.warning("API訪問失敗：無效的token")
                return jsonify({'error': 'Invalid or expired token'}), 401
            
            # 檢查用戶是否被禁用
            if not user.is_active:
                logger.warning(f"API訪問失敗：用戶已被禁用，用戶ID: {user.id}")
                return jsonify({'error': 'User account is disabled'}), 403
            
            request.current_user = user
            return f(*args, **kwargs)
        except Exception as e:
            logger.error(f"認證失敗：{e}")
            return jsonify({'error': 'Authentication failed'}), 401
    
    return decorated_function

def require_admin(f):
    """管理員權限裝飾器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if not hasattr(request, 'current_user'):
            return jsonify({'error': 'Authentication required'}), 401
        
        if not request.current_user.is_admin:
            logger.warning(f"管理員權限訪問失敗：用戶ID {request.current_user.id} 嘗試訪問管理員功能")
            return jsonify({'error': 'Admin privileges required'}), 403
        
        return f(*args, **kwargs)
    
    return decorated_function

def rate_limit(max_requests=100, window_seconds=60):
    """API限流裝飾器"""
    def decorator(f):
        @wraps(f)
        def decorated_function(*args, **kwargs):
            # 獲取客戶端標識（IP或用戶ID）
            client_id = request.remote_addr
            if hasattr(request, 'current_user'):
                client_id = f"user_{request.current_user.id}"
            
            if not rate_limiter.is_allowed(client_id):
                logger.warning(f"API限流觸發：客戶端 {client_id} 超過請求限制")
                return jsonify({
                    'error': 'Rate limit exceeded',
                    'retry_after': rate_limiter.window_seconds
                }), 429
            
            return f(*args, **kwargs)
        return decorated_function
    return decorator

def validate_file_upload(f):
    """文件上傳驗證裝飾器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        if 'file' not in request.files:
            return jsonify({'error': 'No file uploaded'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': 'No file selected'}), 400
        
        # 檢查文件大小
        file.seek(0, 2)  # 移動到文件末尾
        size = file.tell()
        file.seek(0)  # 重置到文件開頭
        
        max_size = 5 * 1024 * 1024  # 5MB
        if size > max_size:
            logger.warning(f"文件上傳失敗：文件過大，大小: {size} bytes")
            return jsonify({'error': f'File too large. Maximum size is {max_size} bytes'}), 400
        
        # 檢查文件類型
        allowed_extensions = {'png', 'jpg', 'jpeg'}
        if '.' not in file.filename:
            return jsonify({'error': 'Invalid file format'}), 400
        
        extension = file.filename.rsplit('.', 1)[1].lower()
        if extension not in allowed_extensions:
            logger.warning(f"文件上傳失敗：不支持的文件類型 {extension}")
            return jsonify({'error': f'File type not allowed. Allowed types: {", ".join(allowed_extensions)}'}), 400
        
        return f(*args, **kwargs)
    return decorated_function

def sanitize_input(f):
    """輸入清理裝飾器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        # 清理JSON輸入
        if request.is_json:
            data = request.get_json()
            if data:
                # 移除潛在的危險字符
                cleaned_data = {}
                for key, value in data.items():
                    if isinstance(value, str):
                        # 移除HTML標籤和腳本
                        import re
                        cleaned_value = re.sub(r'<[^>]+>', '', value)
                        cleaned_value = re.sub(r'<script.*?</script>', '', cleaned_value, flags=re.IGNORECASE)
                        cleaned_data[key] = cleaned_value.strip()
                    else:
                        cleaned_data[key] = value
                
                # 替換原始數據
                request._json = cleaned_data
        
        return f(*args, **kwargs)
    return decorated_function

def log_request(f):
    """請求日誌裝飾器"""
    @wraps(f)
    def decorated_function(*args, **kwargs):
        start_time = time.time()
        
        # 記錄請求信息
        user_id = getattr(request, 'current_user', None)
        user_id = user_id.id if user_id else 'anonymous'
        
        logger.info(f"API請求開始 - 用戶: {user_id}, 方法: {request.method}, 路徑: {request.path}, IP: {request.remote_addr}")
        
        try:
            response = f(*args, **kwargs)
            duration = time.time() - start_time
            logger.info(f"API請求完成 - 用戶: {user_id}, 路徑: {request.path}, 耗時: {duration:.3f}s")
            return response
        except Exception as e:
            duration = time.time() - start_time
            logger.error(f"API請求失敗 - 用戶: {user_id}, 路徑: {request.path}, 耗時: {duration:.3f}s, 錯誤: {e}")
            raise
    
    return decorated_function 