from flask import Blueprint, request, jsonify
from services.admin_service import AdminService
from middlewares.auth_middleware import require_auth, require_admin, rate_limit, sanitize_input, log_request
from utils.logger import logger
from datetime import datetime

admin_bp = Blueprint('admin_bp', __name__)

@admin_bp.route('/dashboard', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_dashboard():
    """獲取管理員儀表板數據"""
    try:
        stats = AdminService.get_dashboard_stats()
        if not stats:
            return jsonify({'error': '無法獲取儀表板數據'}), 500
        
        return jsonify(stats), 200
        
    except Exception as e:
        logger.error(f"獲取儀表板數據時發生錯誤: {e}")
        return jsonify({'error': 'Server error during dashboard retrieval'}), 500

@admin_bp.route('/users', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_users():
    """獲取用戶列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        search = request.args.get('search')
        status = request.args.get('status')
        
        result = AdminService.get_user_list(page, per_page, search, status)
        if not result:
            return jsonify({'error': '無法獲取用戶列表'}), 500
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"獲取用戶列表時發生錯誤: {e}")
        return jsonify({'error': 'Server error during user list retrieval'}), 500

@admin_bp.route('/users/<int:user_id>/status', methods=['PUT'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@sanitize_input
@log_request
def update_user_status(user_id):
    """更新用戶狀態"""
    try:
        data = request.get_json()
        is_active = data.get('is_active')
        is_admin = data.get('is_admin')
        
        user = AdminService.update_user_status(user_id, is_active, is_admin)
        
        return jsonify({
            'message': '用戶狀態更新成功',
            'user': user.to_dict()
        }), 200
        
    except ValueError as e:
        logger.warning(f"更新用戶狀態失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"更新用戶狀態時發生錯誤: {e}")
        return jsonify({'error': 'Server error during user status update'}), 500

@admin_bp.route('/users/<int:user_id>', methods=['DELETE'])
@require_auth
@require_admin
@rate_limit(max_requests=20, window_seconds=60)
@log_request
def delete_user(user_id):
    """刪除用戶"""
    try:
        AdminService.delete_user(user_id)
        
        return jsonify({
            'message': '用戶刪除成功'
        }), 200
        
    except ValueError as e:
        logger.warning(f"刪除用戶失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"刪除用戶時發生錯誤: {e}")
        return jsonify({'error': 'Server error during user deletion'}), 500

@admin_bp.route('/tasks', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_tasks():
    """獲取任務列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        status = request.args.get('status')
        user_id = request.args.get('user_id')
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        
        # 解析日期
        if date_from:
            date_from = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
        if date_to:
            date_to = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
        
        result = AdminService.get_task_list(page, per_page, status, user_id, date_from, date_to)
        if not result:
            return jsonify({'error': '無法獲取任務列表'}), 500
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"獲取任務列表時發生錯誤: {e}")
        return jsonify({'error': 'Server error during task list retrieval'}), 500

@admin_bp.route('/tasks/<int:task_id>/status', methods=['PUT'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@sanitize_input
@log_request
def update_task_status(task_id):
    """更新任務狀態"""
    try:
        data = request.get_json()
        status = data.get('status')
        error_message = data.get('error_message')
        
        if not status:
            return jsonify({'error': '缺少必要字段: status'}), 400
        
        task = AdminService.update_task_status(task_id, status, error_message)
        
        return jsonify({
            'message': '任務狀態更新成功',
            'task': task.to_dict()
        }), 200
        
    except ValueError as e:
        logger.warning(f"更新任務狀態失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"更新任務狀態時發生錯誤: {e}")
        return jsonify({'error': 'Server error during task status update'}), 500

@admin_bp.route('/orders', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_orders():
    """獲取訂單列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        status = request.args.get('status')
        payment_status = request.args.get('payment_status')
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        
        # 解析日期
        if date_from:
            date_from = datetime.fromisoformat(date_from.replace('Z', '+00:00'))
        if date_to:
            date_to = datetime.fromisoformat(date_to.replace('Z', '+00:00'))
        
        result = AdminService.get_order_list(page, per_page, status, payment_status, date_from, date_to)
        if not result:
            return jsonify({'error': '無法獲取訂單列表'}), 500
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"獲取訂單列表時發生錯誤: {e}")
        return jsonify({'error': 'Server error during order list retrieval'}), 500

@admin_bp.route('/printers', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_printers():
    """獲取打印機列表"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 20))
        status = request.args.get('status')
        
        result = AdminService.get_printer_list(page, per_page, status)
        if not result:
            return jsonify({'error': '無法獲取打印機列表'}), 500
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"獲取打印機列表時發生錯誤: {e}")
        return jsonify({'error': 'Server error during printer list retrieval'}), 500

@admin_bp.route('/logs', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def get_logs():
    """獲取系統日誌"""
    try:
        page = int(request.args.get('page', 1))
        per_page = int(request.args.get('per_page', 50))
        level = request.args.get('level')
        date_from = request.args.get('date_from')
        date_to = request.args.get('date_to')
        
        result = AdminService.get_system_logs(page, per_page, level, date_from, date_to)
        if not result:
            return jsonify({'error': '無法獲取系統日誌'}), 500
        
        return jsonify(result), 200
        
    except Exception as e:
        logger.error(f"獲取系統日誌時發生錯誤: {e}")
        return jsonify({'error': 'Server error during log retrieval'}), 500

@admin_bp.route('/revenue', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def get_revenue_stats():
    """獲取收入統計"""
    try:
        days = int(request.args.get('days', 30))
        
        stats = AdminService.get_revenue_stats(days)
        if not stats:
            return jsonify({'error': '無法獲取收入統計'}), 500
        
        return jsonify(stats), 200
        
    except Exception as e:
        logger.error(f"獲取收入統計時發生錯誤: {e}")
        return jsonify({'error': 'Server error during revenue stats retrieval'}), 500

@admin_bp.route('/notifications/send', methods=['POST'])
@require_auth
@require_admin
@rate_limit(max_requests=20, window_seconds=60)
@sanitize_input
@log_request
def send_system_notification():
    """發送系統通知"""
    try:
        data = request.get_json()
        title = data.get('title')
        message = data.get('message')
        user_ids = data.get('user_ids')  # 可選，如果不提供則發送給所有用戶
        notification_type = data.get('notification_type', 'system')
        
        if not title or not message:
            return jsonify({'error': '缺少必要字段: title, message'}), 400
        
        AdminService.send_system_notification(title, message, user_ids, notification_type)
        
        return jsonify({
            'message': '系統通知發送成功'
        }), 200
        
    except Exception as e:
        logger.error(f"發送系統通知時發生錯誤: {e}")
        return jsonify({'error': 'Server error during notification sending'}), 500
