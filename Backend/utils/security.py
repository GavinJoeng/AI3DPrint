import hashlib
import hmac
import base64
import os
from datetime import datetime, timedelta
from utils.logger import logger

class SecurityUtils:
    """安全工具類"""
    
    @staticmethod
    def generate_secure_token(data, secret_key, expiration_hours=24):
        """生成安全token"""
        timestamp = datetime.utcnow().isoformat()
        message = f"{data}:{timestamp}"
        
        # 使用HMAC生成簽名
        signature = hmac.new(
            secret_key.encode('utf-8'),
            message.encode('utf-8'),
            hashlib.sha256
        ).hexdigest()
        
        # 組合token
        token_data = f"{data}:{timestamp}:{signature}"
        return base64.b64encode(token_data.encode('utf-8')).decode('utf-8')
    
    @staticmethod
    def verify_secure_token(token, secret_key, max_age_hours=24):
        """驗證安全token"""
        try:
            # 解碼token
            token_data = base64.b64decode(token.encode('utf-8')).decode('utf-8')
            parts = token_data.split(':')
            
            if len(parts) != 3:
                return None
            
            data, timestamp, signature = parts
            
            # 檢查時間戳
            token_time = datetime.fromisoformat(timestamp)
            if datetime.utcnow() - token_time > timedelta(hours=max_age_hours):
                logger.warning("Token已過期")
                return None
            
            # 驗證簽名
            message = f"{data}:{timestamp}"
            expected_signature = hmac.new(
                secret_key.encode('utf-8'),
                message.encode('utf-8'),
                hashlib.sha256
            ).hexdigest()
            
            if hmac.compare_digest(signature, expected_signature):
                return data
            else:
                logger.warning("Token簽名驗證失敗")
                return None
                
        except Exception as e:
            logger.error(f"Token驗證失敗：{e}")
            return None
    
    @staticmethod
    def hash_password(password, salt=None):
        """哈希密碼"""
        if salt is None:
            salt = os.urandom(32).hex()
        
        # 使用PBKDF2進行密碼哈希
        import hashlib
        hash_obj = hashlib.pbkdf2_hmac(
            'sha256',
            password.encode('utf-8'),
            salt.encode('utf-8'),
            100000  # 迭代次數
        )
        
        return salt, hash_obj.hex()
    
    @staticmethod
    def verify_password(password, salt, hash_value):
        """驗證密碼"""
        try:
            _, new_hash = SecurityUtils.hash_password(password, salt)
            return hmac.compare_digest(hash_value, new_hash)
        except Exception as e:
            logger.error(f"密碼驗證失敗：{e}")
            return False
    
    @staticmethod
    def sanitize_filename(filename):
        """清理文件名"""
        import re
        # 移除危險字符
        safe_filename = re.sub(r'[^\w\-_\.]', '_', filename)
        # 限制長度
        if len(safe_filename) > 100:
            name, ext = os.path.splitext(safe_filename)
            safe_filename = name[:100-len(ext)] + ext
        return safe_filename
    
    @staticmethod
    def validate_file_content(file_stream, allowed_types=None):
        """驗證文件內容"""
        if allowed_types is None:
            allowed_types = {'png', 'jpg', 'jpeg'}
        
        try:
            # 讀取文件頭部來判斷文件類型
            header = file_stream.read(8)
            file_stream.seek(0)  # 重置位置
            
            # PNG文件頭
            if header.startswith(b'\x89PNG\r\n\x1a\n'):
                return 'png' in allowed_types
            
            # JPEG文件頭
            if header.startswith(b'\xff\xd8\xff'):
                return 'jpg' in allowed_types or 'jpeg' in allowed_types
            
            # GIF文件頭
            if header.startswith(b'GIF87a') or header.startswith(b'GIF89a'):
                return 'gif' in allowed_types
            
            return False
            
        except Exception as e:
            logger.error(f"文件內容驗證失敗：{e}")
            return False
    
    @staticmethod
    def generate_csrf_token():
        """生成CSRF token"""
        return os.urandom(32).hex()
    
    @staticmethod
    def validate_csrf_token(token, stored_token):
        """驗證CSRF token"""
        return hmac.compare_digest(token, stored_token)
    
    @staticmethod
    def encrypt_sensitive_data(data, key):
        """加密敏感數據"""
        from cryptography.fernet import Fernet
        try:
            f = Fernet(key)
            encrypted_data = f.encrypt(data.encode('utf-8'))
            return base64.b64encode(encrypted_data).decode('utf-8')
        except Exception as e:
            logger.error(f"數據加密失敗：{e}")
            return None
    
    @staticmethod
    def decrypt_sensitive_data(encrypted_data, key):
        """解密敏感數據"""
        from cryptography.fernet import Fernet
        try:
            f = Fernet(key)
            decoded_data = base64.b64decode(encrypted_data.encode('utf-8'))
            decrypted_data = f.decrypt(decoded_data)
            return decrypted_data.decode('utf-8')
        except Exception as e:
            logger.error(f"數據解密失敗：{e}")
            return None 