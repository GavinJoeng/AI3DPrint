from models.base import db
from datetime import datetime
import jwt
from config.config import Config
from werkzeug.security import generate_password_hash, check_password_hash
import uuid

class User(db.Model):
    __tablename__ = 'users'
    
    id = db.Column(db.Integer, primary_key=True)
    username = db.Column(db.String(80), unique=True, nullable=True)
    email = db.Column(db.String(120), unique=True, nullable=True)
    phone = db.Column(db.String(20), unique=True, nullable=True)
    password_hash = db.Column(db.String(255), nullable=True)
    
    # 第三方登入相關
    wechat_openid = db.Column(db.String(100), unique=True, nullable=True)
    alipay_userid = db.Column(db.String(100), unique=True, nullable=True)
    
    # 用戶狀態
    is_guest = db.Column(db.Boolean, default=False)
    is_active = db.Column(db.Boolean, default=True)
    is_admin = db.Column(db.Boolean, default=False)
    
    # 時間戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 關聯
    orders = db.relationship('Order', back_populates='user', lazy=True, overlaps="user")
    tasks = db.relationship('Task', back_populates='user', lazy=True, overlaps="user")
    
    def __init__(self, **kwargs):
        super(User, self).__init__(**kwargs)
        if not self.username and not self.email and not self.phone:
            self.is_guest = True
    
    def set_password(self, password):
        self.password_hash = generate_password_hash(password)
    
    def check_password(self, password):
        return check_password_hash(self.password_hash, password)
    
    def generate_token(self):
        """生成JWT token"""
        payload = {
            'user_id': self.id,
            'username': self.username,
            'is_guest': self.is_guest,
            'is_admin': self.is_admin,
            'exp': datetime.utcnow() + Config.JWT_EXPIRATION_DELTA
        }
        return jwt.encode(payload, Config.SECRET_KEY, algorithm='HS256')
    
    @staticmethod
    def verify_token(token):
        """驗證JWT token"""
        try:
            payload = jwt.decode(token, Config.SECRET_KEY, algorithms=['HS256'])
            return User.query.get(payload['user_id'])
        except jwt.ExpiredSignatureError:
            return None
        except jwt.InvalidTokenError:
            return None
    
    def to_dict(self):
        """轉換為字典格式"""
        return {
            'id': self.id,
            'username': self.username,
            'email': self.email,
            'phone': self.phone,
            'is_guest': self.is_guest,
            'is_active': self.is_active,
            'is_admin': self.is_admin,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }
    
    def __repr__(self):
        return f'<User {self.username or self.email or self.phone or "Guest"}>'
