import pytest
import json
from flask import url_for


class TestUserAPI:
    """用戶API集成測試類"""

    def test_register_user_success(self, client):
        """測試用戶註冊API成功"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com',
            'is_admin': False
        }
        
        response = client.post('/api/user/register',
                             data=json.dumps(user_data),
                             content_type='application/json')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'message' in data
        assert 'token' in data
        assert 'user' in data
        assert data['user']['username'] == 'testuser'
        assert data['user']['email'] == 'test@example.com'

    def test_register_user_missing_fields(self, client):
        """測試用戶註冊缺少必要字段"""
        user_data = {
            'username': 'testuser'
            # 缺少password和email
        }
        
        response = client.post('/api/user/register',
                             data=json.dumps(user_data),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_register_user_duplicate_username(self, client):
        """測試用戶註冊重複用戶名"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        # 第一次註冊
        response1 = client.post('/api/user/register',
                              data=json.dumps(user_data),
                              content_type='application/json')
        assert response1.status_code == 201
        
        # 第二次註冊相同用戶名
        response2 = client.post('/api/user/register',
                              data=json.dumps(user_data),
                              content_type='application/json')
        assert response2.status_code == 400
        data = json.loads(response2.data)
        assert 'error' in data

    def test_login_user_success(self, client):
        """測試用戶登錄API成功"""
        # 先註冊用戶
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        client.post('/api/user/register',
                   data=json.dumps(user_data),
                   content_type='application/json')
        
        # 登錄
        login_data = {
            'username': 'testuser',
            'password': 'testpass123'
        }
        
        response = client.post('/api/user/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data
        assert 'token' in data
        assert 'user' in data
        assert data['user']['username'] == 'testuser'

    def test_login_user_invalid_credentials(self, client):
        """測試用戶登錄無效憑證"""
        login_data = {
            'username': 'nonexistent',
            'password': 'wrongpass'
        }
        
        response = client.post('/api/user/login',
                             data=json.dumps(login_data),
                             content_type='application/json')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data

    def test_create_guest_user(self, client):
        """測試創建訪客用戶API"""
        response = client.post('/api/user/guest')
        
        assert response.status_code == 201
        data = json.loads(response.data)
        assert 'message' in data
        assert 'token' in data
        assert 'user' in data
        assert data['user']['is_guest'] is True
        assert data['user']['username'].startswith('guest_')

    def test_get_user_profile_authenticated(self, client, auth_headers):
        """測試獲取用戶資料（已認證）"""
        response = client.get('/api/user/profile',
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'user' in data
        assert data['user']['username'] == 'testuser'

    def test_get_user_profile_unauthenticated(self, client):
        """測試獲取用戶資料（未認證）"""
        response = client.get('/api/user/profile')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data

    def test_update_user_profile_authenticated(self, client, auth_headers):
        """測試更新用戶資料（已認證）"""
        update_data = {
            'email': 'newemail@example.com',
            'phone': '1234567890'
        }
        
        response = client.put('/api/user/profile',
                            data=json.dumps(update_data),
                            content_type='application/json',
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data

    def test_update_user_profile_unauthenticated(self, client):
        """測試更新用戶資料（未認證）"""
        update_data = {
            'email': 'newemail@example.com'
        }
        
        response = client.put('/api/user/profile',
                            data=json.dumps(update_data),
                            content_type='application/json')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data

    def test_change_password_authenticated(self, client, auth_headers):
        """測試修改密碼（已認證）"""
        password_data = {
            'old_password': 'testpass123',
            'new_password': 'newpass123'
        }
        
        response = client.put('/api/user/password',
                            data=json.dumps(password_data),
                            content_type='application/json',
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data

    def test_change_password_wrong_old_password(self, client, auth_headers):
        """測試修改密碼時舊密碼錯誤"""
        password_data = {
            'old_password': 'wrongpass',
            'new_password': 'newpass123'
        }
        
        response = client.put('/api/user/password',
                            data=json.dumps(password_data),
                            content_type='application/json',
                            headers=auth_headers)
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_change_password_unauthenticated(self, client):
        """測試修改密碼（未認證）"""
        password_data = {
            'old_password': 'testpass123',
            'new_password': 'newpass123'
        }
        
        response = client.put('/api/user/password',
                            data=json.dumps(password_data),
                            content_type='application/json')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data

    def test_get_all_users_admin(self, client, admin_headers):
        """測試獲取所有用戶（管理員）"""
        response = client.get('/api/user/all',
                            headers=admin_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'users' in data
        assert isinstance(data['users'], list)

    def test_get_all_users_non_admin(self, client, auth_headers):
        """測試獲取所有用戶（非管理員）"""
        response = client.get('/api/user/all',
                            headers=auth_headers)
        
        assert response.status_code == 403
        data = json.loads(response.data)
        assert 'error' in data

    def test_get_all_users_unauthenticated(self, client):
        """測試獲取所有用戶（未認證）"""
        response = client.get('/api/user/all')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data

    def test_deactivate_user_admin(self, client, admin_headers, test_user):
        """測試停用用戶（管理員）"""
        response = client.put(f'/api/user/{test_user.id}/deactivate',
                            headers=admin_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data

    def test_activate_user_admin(self, client, admin_headers, test_user):
        """測試啟用用戶（管理員）"""
        # 先停用用戶
        client.put(f'/api/user/{test_user.id}/deactivate',
                  headers=admin_headers)
        
        # 再啟用用戶
        response = client.put(f'/api/user/{test_user.id}/activate',
                            headers=admin_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data

    def test_deactivate_user_non_admin(self, client, auth_headers, test_user):
        """測試停用用戶（非管理員）"""
        response = client.put(f'/api/user/{test_user.id}/deactivate',
                            headers=auth_headers)
        
        assert response.status_code == 403
        data = json.loads(response.data)
        assert 'error' in data

    def test_rate_limiting(self, client):
        """測試速率限制"""
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        # 快速發送多個請求
        for i in range(10):
            response = client.post('/api/user/register',
                                 data=json.dumps(user_data),
                                 content_type='application/json')
            if response.status_code == 429:  # Too Many Requests
                break
        
        # 至少應該有一個請求被限制
        assert any(response.status_code == 429 for response in [response])

    def test_input_validation(self, client):
        """測試輸入驗證"""
        # 測試無效的郵箱格式
        user_data = {
            'username': 'testuser',
            'password': 'testpass123',
            'email': 'invalid-email'
        }
        
        response = client.post('/api/user/register',
                             data=json.dumps(user_data),
                             content_type='application/json')
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_sql_injection_protection(self, client):
        """測試SQL注入防護"""
        # 嘗試SQL注入攻擊
        user_data = {
            'username': "'; DROP TABLE users; --",
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        response = client.post('/api/user/register',
                             data=json.dumps(user_data),
                             content_type='application/json')
        
        # 應該返回錯誤而不是執行SQL注入
        assert response.status_code in [400, 422]
        data = json.loads(response.data)
        assert 'error' in data

    def test_xss_protection(self, client):
        """測試XSS防護"""
        # 嘗試XSS攻擊
        user_data = {
            'username': '<script>alert("xss")</script>',
            'password': 'testpass123',
            'email': 'test@example.com'
        }
        
        response = client.post('/api/user/register',
                             data=json.dumps(user_data),
                             content_type='application/json')
        
        # 應該返回錯誤或正確處理
        assert response.status_code in [400, 201]
        if response.status_code == 201:
            data = json.loads(response.data)
            # 確保腳本標籤被轉義或移除
            assert '<script>' not in str(data) 