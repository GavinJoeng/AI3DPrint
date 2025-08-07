import requests
from models.user_model import User
from models.base import db
from utils.logger import logger
from config.config import Config
import uuid
from sqlalchemy import or_

class UserService:
    
    @staticmethod
    def create_guest_user():
        """創建遊客用戶"""
        try:
            guest_user = User(
                username=f"guest_{uuid.uuid4().hex[:8]}",
                is_guest=True
            )
            db.session.add(guest_user)
            db.session.commit()
            logger.info(f"創建遊客用戶成功，ID: {guest_user.id}")
            return guest_user
        except Exception as e:
            db.session.rollback()
            logger.error(f"創建遊客用戶失敗：{e}")
            raise
    
    @staticmethod
    def register_user(username, email=None, phone=None, password=None, is_admin=False):
        """註冊新用戶"""
        try:
            # 檢查用戶是否已存在
            conditions = [User.username == username]
            if email:
                conditions.append(User.email == email)
            if phone:
                conditions.append(User.phone == phone)
            
            existing_user = User.query.filter(or_(*conditions)).first()
            
            if existing_user:
                raise ValueError("用戶已存在")
            
            user = User(
                username=username,
                email=email,
                phone=phone,
                is_guest=False,
                is_admin=is_admin
            )
            
            if password:
                user.set_password(password)
            
            db.session.add(user)
            db.session.commit()
            logger.info(f"用戶註冊成功，ID: {user.id}")
            return user
        except Exception as e:
            db.session.rollback()
            logger.error(f"用戶註冊失敗：{e}")
            raise
    
    @staticmethod
    def login_user(username, password):
        """用戶登入"""
        try:
            user = User.query.filter(
                (User.username == username) |
                (User.email == username) |
                (User.phone == username)
            ).first()
            
            if not user or not user.check_password(password):
                raise ValueError("用戶名或密碼錯誤")
            
            if not user.is_active:
                raise ValueError("用戶已被禁用")
            
            logger.info(f"用戶登入成功，ID: {user.id}")
            return user
        except Exception as e:
            logger.error(f"用戶登入失敗：{e}")
            raise
    
    @staticmethod
    def wechat_login(code):
        """微信登入"""
        try:
            # 這裡應該調用微信API獲取openid
            # 簡化實現，實際需要調用微信API
            wechat_user_info = UserService._get_wechat_user_info(code)
            
            # 查找或創建用戶
            user = User.query.filter_by(wechat_openid=wechat_user_info['openid']).first()
            
            if not user:
                user = User(
                    username=f"wechat_{wechat_user_info['openid'][:8]}",
                    wechat_openid=wechat_user_info['openid'],
                    is_guest=False
                )
                db.session.add(user)
                db.session.commit()
                logger.info(f"微信用戶創建成功，ID: {user.id}")
            
            return user
        except Exception as e:
            db.session.rollback()
            logger.error(f"微信登入失敗：{e}")
            raise
    
    @staticmethod
    def alipay_login(auth_code):
        """支付寶登入"""
        try:
            # 這裡應該調用支付寶API獲取userid
            # 簡化實現，實際需要調用支付寶API
            alipay_user_info = UserService._get_alipay_user_info(auth_code)
            
            # 查找或創建用戶
            user = User.query.filter_by(alipay_userid=alipay_user_info['userid']).first()
            
            if not user:
                user = User(
                    username=f"alipay_{alipay_user_info['userid'][:8]}",
                    alipay_userid=alipay_user_info['userid'],
                    is_guest=False
                )
                db.session.add(user)
                db.session.commit()
                logger.info(f"支付寶用戶創建成功，ID: {user.id}")
            
            return user
        except Exception as e:
            db.session.rollback()
            logger.error(f"支付寶登入失敗：{e}")
            raise
    
    @staticmethod
    def get_user_by_id(user_id):
        """根據ID獲取用戶"""
        return User.query.get(user_id)
    
    @staticmethod
    def update_user_profile(user_id, **kwargs):
        """更新用戶資料"""
        try:
            user = User.query.get(user_id)
            if not user:
                raise ValueError("用戶不存在")
            
            for key, value in kwargs.items():
                if hasattr(user, key):
                    setattr(user, key, value)
            
            db.session.commit()
            logger.info(f"用戶資料更新成功，ID: {user_id}")
            return user
        except Exception as e:
            db.session.rollback()
            logger.error(f"更新用戶資料失敗：{e}")
            raise
    
    @staticmethod
    def _get_wechat_user_info(code):
        """獲取微信用戶信息（簡化實現）"""
        # 實際實現需要調用微信API
        # https://developers.weixin.qq.com/miniprogram/dev/api-backend/open-api/login/auth.code2Session.html
        return {
            'openid': f'wx_{code}_{uuid.uuid4().hex[:16]}',
            'nickname': '微信用戶'
        }
    
    @staticmethod
    def _get_alipay_user_info(auth_code):
        """獲取支付寶用戶信息（簡化實現）"""
        # 實際實現需要調用支付寶API
        # https://opendocs.alipay.com/open/218/105325
        return {
            'userid': f'ali_{auth_code}_{uuid.uuid4().hex[:16]}',
            'nickname': '支付寶用戶'
        }
