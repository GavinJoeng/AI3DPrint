import pytest
from werkzeug.security import check_password_hash
from services.user_service import UserService
from models.user_model import User


class TestUserService:
    """用戶服務測試類"""

    def test_register_user_success(self, db_session):
        """測試用戶註冊成功"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com',
            'is_admin': False
        }
        
        user = UserService.register_user(**user_data)
        
        assert user is not None
        assert user.username == 'testuser'
        assert user.email == 'test@example.com'
        assert user.is_admin is False
        assert check_password_hash(user.password_hash, 'testpass123')
        assert user.is_active is True

    def test_register_user_duplicate_username(self, db_session):
        """測試重複用戶名註冊"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        # 第一次註冊
        UserService.register_user(**user_data)
        
        # 第二次註冊相同用戶名
        with pytest.raises(ValueError, match='用戶已存在'):
            UserService.register_user(**user_data)

    def test_register_user_duplicate_email(self, db_session):
        """測試重複郵箱註冊"""
        user_data1 = {
            'username': 'user1',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        user_data2 = {
            'username': 'user2',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        # 第一次註冊
        UserService.register_user(**user_data1)
        
        # 第二次註冊相同郵箱
        with pytest.raises(ValueError, match='用戶已存在'):
            UserService.register_user(**user_data2)

    def test_login_user_success(self, db_session):
        """測試用戶登錄成功"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        UserService.register_user(**user_data)
        
        user = UserService.login_user('testuser', 'testpass123')
        
        assert user is not None
        assert user.username == 'testuser'

    def test_login_user_invalid_credentials(self, db_session):
        """測試無效憑證登錄"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        UserService.register_user(**user_data)
        
        # 錯誤密碼
        with pytest.raises(ValueError, match='用戶名或密碼錯誤'):
            UserService.login_user('testuser', 'wrongpass')

    def test_login_user_nonexistent_user(self, db_session):
        """測試不存在的用戶登錄"""
        with pytest.raises(ValueError, match='用戶名或密碼錯誤'):
            UserService.login_user('nonexistent', 'testpass123')

    def test_create_guest_user(self, db_session):
        """測試創建訪客用戶"""
        guest = UserService.create_guest_user()
        
        assert guest is not None
        assert guest.is_guest is True
        assert guest.username.startswith('guest_')
        assert guest.is_active is True

    def test_get_user_by_id(self, db_session):
        """測試根據ID獲取用戶"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        created_user = UserService.register_user(**user_data)
        retrieved_user = UserService.get_user_by_id(created_user.id)
        
        assert retrieved_user is not None
        assert retrieved_user.id == created_user.id
        assert retrieved_user.username == 'testuser'

    def test_get_user_by_id_nonexistent(self, db_session):
        """測試獲取不存在的用戶"""
        user = UserService.get_user_by_id(999)
        assert user is None

    def test_update_user_profile(self, db_session):
        """測試更新用戶資料"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        user = UserService.register_user(**user_data)
        
        update_data = {
            'email': 'newemail@example.com',
            'phone': '1234567890'
        }
        
        updated_user = UserService.update_user_profile(user.id, **update_data)
        
        assert updated_user.email == 'newemail@example.com'
        assert updated_user.phone == '1234567890'

    def test_register_user_without_password(self, db_session):
        """測試註冊用戶不提供密碼"""
        user_data = {
            'username': 'testuser',
            'email': 'test@example.com'
        }
        
        user = UserService.register_user(**user_data)
        
        assert user is not None
        assert user.username == 'testuser'
        assert user.password_hash is None

    def test_register_user_with_phone(self, db_session):
        """測試註冊用戶提供電話號碼"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com',
            'phone': '1234567890'
        }
        
        user = UserService.register_user(**user_data)
        
        assert user is not None
        assert user.phone == '1234567890'

    def test_register_user_admin(self, db_session):
        """測試註冊管理員用戶"""
        user_data = {
            'username': 'admin',
            'password': 'admin123',
            'email': 'admin@example.com',
            'is_admin': True
        }
        
        user = UserService.register_user(**user_data)
        
        assert user is not None
        assert user.is_admin is True

    def test_login_user_by_email(self, db_session):
        """測試通過郵箱登錄"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        UserService.register_user(**user_data)
        
        user = UserService.login_user('test@example.com', 'testpass123')
        
        assert user is not None
        assert user.username == 'testuser'

    def test_login_user_by_phone(self, db_session):
        """測試通過電話號碼登錄"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com',
            'phone': '1234567890'
        }
        
        UserService.register_user(**user_data)
        
        user = UserService.login_user('1234567890', 'testpass123')
        
        assert user is not None
        assert user.username == 'testuser'

    def test_login_user_inactive(self, db_session):
        """測試登錄被禁用的用戶"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        user = UserService.register_user(**user_data)
        
        # 禁用用戶
        user.is_active = False
        db_session.commit()
        
        with pytest.raises(ValueError, match='用戶已被禁用'):
            UserService.login_user('testuser', 'testpass123')

    def test_register_user_duplicate_phone(self, db_session):
        """測試重複電話號碼註冊"""
        user_data1 = {
            'username': 'user1',
            'password': 'testpass123',
            'email': 'user1@example.com',
            'phone': '1234567890'
        }
        
        user_data2 = {
            'username': 'user2',
            'password': 'testpass123',
            'email': 'user2@example.com',
            'phone': '1234567890'
        }
        
        # 第一次註冊
        UserService.register_user(**user_data1)
        
        # 第二次註冊相同電話號碼
        with pytest.raises(ValueError, match='用戶已存在'):
            UserService.register_user(**user_data2) 