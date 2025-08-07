from flask import Blueprint, request, jsonify
from services.notification_service import NotificationService
from middlewares.auth_middleware import require_auth, rate_limit, sanitize_input, log_request
from utils.logger import logger

notification_bp = Blueprint('notification_bp', __name__)

@notification_bp.route('/list', methods=['GET'])
@require_auth
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_notifications():
    """獲取用戶通知列表"""
    try:
        user = request.current_user
        status = request.args.get('status')
        notification_type = request.args.get('type')
        limit = int(request.args.get('limit', 50))
        
        notifications = NotificationService.get_user_notifications(
            user.id, status, notification_type, limit
        )
        
        return jsonify({
            'notifications': notifications
        }), 200
        
    except Exception as e:
        logger.error(f"獲取通知列表時發生錯誤: {e}")
        return jsonify({'error': 'Server error during notification retrieval'}), 500

@notification_bp.route('/unread/count', methods=['GET'])
@require_auth
@rate_limit(max_requests=200, window_seconds=60)
@log_request
def get_unread_count():
    """獲取未讀通知數量"""
    try:
        user = request.current_user
        count = NotificationService.get_unread_count(user.id)
        
        return jsonify({
            'unread_count': count
        }), 200
        
    except Exception as e:
        logger.error(f"獲取未讀通知數量時發生錯誤: {e}")
        return jsonify({'error': 'Server error during unread count retrieval'}), 500

@notification_bp.route('/<int:notification_id>/read', methods=['POST'])
@require_auth
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def mark_as_read(notification_id):
    """標記通知為已讀"""
    try:
        user = request.current_user
        notification = NotificationService.mark_as_read(notification_id, user.id)
        
        return jsonify({
            'message': '通知已標記為已讀',
            'notification': notification.to_dict()
        }), 200
        
    except ValueError as e:
        logger.warning(f"標記通知為已讀失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"標記通知為已讀時發生錯誤: {e}")
        return jsonify({'error': 'Server error during mark as read'}), 500

@notification_bp.route('/read/all', methods=['POST'])
@require_auth
@rate_limit(max_requests=20, window_seconds=60)
@log_request
def mark_all_as_read():
    """標記所有通知為已讀"""
    try:
        user = request.current_user
        count = NotificationService.mark_all_as_read(user.id)
        
        return jsonify({
            'message': f'已標記 {count} 條通知為已讀'
        }), 200
        
    except Exception as e:
        logger.error(f"標記所有通知為已讀時發生錯誤: {e}")
        return jsonify({'error': 'Server error during mark all as read'}), 500

@notification_bp.route('/<int:notification_id>', methods=['DELETE'])
@require_auth
@rate_limit(max_requests=20, window_seconds=60)
@log_request
def delete_notification(notification_id):
    """刪除通知"""
    try:
        user = request.current_user
        NotificationService.delete_notification(notification_id, user.id)
        
        return jsonify({
            'message': '通知已刪除'
        }), 200
        
    except ValueError as e:
        logger.warning(f"刪除通知失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"刪除通知時發生錯誤: {e}")
        return jsonify({'error': 'Server error during notification deletion'}), 500

@notification_bp.route('/create', methods=['POST'])
@require_auth
@rate_limit(max_requests=20, window_seconds=60)
@sanitize_input
@log_request
def create_notification():
    """創建通知（管理員功能）"""
    try:
        user = request.current_user
        data = request.get_json()
        
        # 檢查必要字段
        required_fields = ['title', 'message']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'缺少必要字段: {field}'}), 400
        
        notification = NotificationService.create_notification(
            user_id=user.id,
            title=data['title'],
            message=data['message'],
            notification_type=data.get('notification_type', 'system'),
            priority=data.get('priority', 'normal'),
            related_task_id=data.get('related_task_id'),
            related_order_id=data.get('related_order_id'),
            related_printer_id=data.get('related_printer_id'),
            is_push=data.get('is_push', True),
            is_email=data.get('is_email', False),
            is_sms=data.get('is_sms', False)
        )
        
        return jsonify({
            'message': '通知創建成功',
            'notification': notification.to_dict()
        }), 201
        
    except Exception as e:
        logger.error(f"創建通知時發生錯誤: {e}")
        return jsonify({'error': 'Server error during notification creation'}), 500

@notification_bp.route('/settings', methods=['GET'])
@require_auth
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def get_notification_settings():
    """獲取通知設置"""
    try:
        user = request.current_user
        
        # 這裡應該從用戶設置中獲取通知偏好
        # 暫時返回默認設置
        settings = {
            'push_notifications': True,
            'email_notifications': False,
            'sms_notifications': False,
            'task_status_notifications': True,
            'payment_notifications': True,
            'system_notifications': True,
            'printer_notifications': False
        }
        
        return jsonify({
            'settings': settings
        }), 200
        
    except Exception as e:
        logger.error(f"獲取通知設置時發生錯誤: {e}")
        return jsonify({'error': 'Server error during settings retrieval'}), 500

@notification_bp.route('/settings', methods=['PUT'])
@require_auth
@rate_limit(max_requests=20, window_seconds=60)
@sanitize_input
@log_request
def update_notification_settings():
    """更新通知設置"""
    try:
        user = request.current_user
        data = request.get_json()
        
        # 這裡應該更新用戶的通知設置
        # 暫時只記錄日誌
        logger.info(f"用戶 {user.id} 更新通知設置: {data}")
        
        return jsonify({
            'message': '通知設置已更新'
        }), 200
        
    except Exception as e:
        logger.error(f"更新通知設置時發生錯誤: {e}")
        return jsonify({'error': 'Server error during settings update'}), 500 