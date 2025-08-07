from datetime import timedelta
import os

class Config:
    SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://root:GavinJoeng@localhost:3306/figurine_db'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    UPLOAD_FOLDER = './static/uploads/'
    MODEL_FOLDER = './static/output_models/'
    OCTOPRINT_API = 'http://localhost:5001/api/files/local'
    OCTOPRINT_KEY = 'your_api_key_here'
    
    # JWT 配置
    SECRET_KEY = os.environ.get('SECRET_KEY') or 'your-secret-key-here'
    JWT_EXPIRATION_DELTA = timedelta(hours=24)
    
    # 第三方登入配置
    WECHAT_APP_ID = os.environ.get('WECHAT_APP_ID')
    WECHAT_APP_SECRET = os.environ.get('WECHAT_APP_SECRET')
    
    ALIPAY_APP_ID = os.environ.get('ALIPAY_APP_ID')
    ALIPAY_PRIVATE_KEY = os.environ.get('ALIPAY_PRIVATE_KEY')
    ALIPAY_PUBLIC_KEY = os.environ.get('ALIPAY_PUBLIC_KEY')
    
    # 文件上傳限制
    MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg'}
