from flask import Blueprint, request, jsonify
from services.user_service import UserService
from models.user_model import User
from utils.logger import logger
from middlewares.auth_middleware import require_auth, rate_limit, sanitize_input, log_request

user_bp = Blueprint('user_bp', __name__)



@user_bp.route('/register', methods=['POST'])
@rate_limit(max_requests=5, window_seconds=300)  # 限制註冊頻率
@sanitize_input
@log_request
def register():
    """用戶註冊"""
    try:
        data = request.get_json()
        username = data.get('username')
        email = data.get('email')
        phone = data.get('phone')
        password = data.get('password')
        is_admin = data.get('is_admin', False)
        
        if not username:
            return jsonify({'error': 'Username is required'}), 400
        
        user = UserService.register_user(username, email, phone, password, is_admin)
        token = user.generate_token()
        
        logger.info(f"用戶註冊成功，ID: {user.id}")
        return jsonify({
            'message': 'Registration successful',
            'user': user.to_dict(),
            'token': token
        }), 201
        
    except ValueError as e:
        logger.warning(f"註冊失敗：{e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"註冊時發生錯誤：{e}")
        return jsonify({'error': 'Server error during registration'}), 500

@user_bp.route('/login', methods=['POST'])
@rate_limit(max_requests=10, window_seconds=300)  # 限制登入頻率
@sanitize_input
@log_request
def login():
    """用戶登入"""
    try:
        data = request.get_json()
        username = data.get('username')
        password = data.get('password')
        
        if not username or not password:
            return jsonify({'error': 'Username and password are required'}), 400
        
        user = UserService.login_user(username, password)
        token = user.generate_token()
        
        logger.info(f"用戶登入成功，ID: {user.id}")
        return jsonify({
            'message': 'Login successful',
            'user': user.to_dict(),
            'token': token
        }), 200
        
    except ValueError as e:
        logger.warning(f"登入失敗：{e}")
        return jsonify({'error': str(e)}), 401
    except Exception as e:
        logger.error(f"登入時發生錯誤：{e}")
        return jsonify({'error': 'Server error during login'}), 500

@user_bp.route('/guest', methods=['POST'])
def create_guest():
    """創建遊客用戶"""
    try:
        user = UserService.create_guest_user()
        token = user.generate_token()
        
        logger.info(f"遊客用戶創建成功，ID: {user.id}")
        return jsonify({
            'message': 'Guest user created',
            'user': user.to_dict(),
            'token': token
        }), 201
        
    except Exception as e:
        logger.error(f"創建遊客用戶時發生錯誤：{e}")
        return jsonify({'error': 'Server error during guest creation'}), 500

@user_bp.route('/wechat/login', methods=['POST'])
def wechat_login():
    """微信登入"""
    try:
        data = request.get_json()
        code = data.get('code')
        
        if not code:
            return jsonify({'error': 'WeChat code is required'}), 400
        
        user = UserService.wechat_login(code)
        token = user.generate_token()
        
        logger.info(f"微信登入成功，ID: {user.id}")
        return jsonify({
            'message': 'WeChat login successful',
            'user': user.to_dict(),
            'token': token
        }), 200
        
    except Exception as e:
        logger.error(f"微信登入時發生錯誤：{e}")
        return jsonify({'error': 'Server error during WeChat login'}), 500

@user_bp.route('/alipay/login', methods=['POST'])
def alipay_login():
    """支付寶登入"""
    try:
        data = request.get_json()
        auth_code = data.get('auth_code')
        
        if not auth_code:
            return jsonify({'error': 'Alipay auth code is required'}), 400
        
        user = UserService.alipay_login(auth_code)
        token = user.generate_token()
        
        logger.info(f"支付寶登入成功，ID: {user.id}")
        return jsonify({
            'message': 'Alipay login successful',
            'user': user.to_dict(),
            'token': token
        }), 200
        
    except Exception as e:
        logger.error(f"支付寶登入時發生錯誤：{e}")
        return jsonify({'error': 'Server error during Alipay login'}), 500

@user_bp.route('/profile', methods=['GET'])
@require_auth
def get_profile():
    """獲取用戶資料"""
    try:
        user = request.current_user
        return jsonify({
            'user': user.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"獲取用戶資料時發生錯誤：{e}")
        return jsonify({'error': 'Server error during profile retrieval'}), 500

@user_bp.route('/profile', methods=['PUT'])
@require_auth
def update_profile():
    """更新用戶資料"""
    try:
        user = request.current_user
        data = request.get_json()
        
        # 只允許更新特定欄位
        allowed_fields = ['username', 'email', 'phone']
        update_data = {k: v for k, v in data.items() if k in allowed_fields}
        
        if not update_data:
            return jsonify({'error': 'No valid fields to update'}), 400
        
        updated_user = UserService.update_user_profile(user.id, **update_data)
        
        logger.info(f"用戶資料更新成功，ID: {user.id}")
        return jsonify({
            'message': 'Profile updated successfully',
            'user': updated_user.to_dict()
        }), 200
        
    except ValueError as e:
        logger.warning(f"更新用戶資料失敗：{e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"更新用戶資料時發生錯誤：{e}")
        return jsonify({'error': 'Server error during profile update'}), 500
