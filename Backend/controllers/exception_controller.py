from flask import Blueprint, request, jsonify
from services.exception_service import ExceptionService
from middlewares.auth_middleware import require_auth, require_admin, rate_limit, log_request
from utils.logger import logger
from datetime import datetime, timedelta
from models.exception_model import ExceptionLog, Alert
from sqlalchemy import func, and_
from models.base import db

exception_bp = Blueprint('exception_bp', __name__)

@exception_bp.route('/exceptions', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_exceptions():
    """獲取異常列表"""
    try:
        severity = request.args.get('severity')
        status = request.args.get('status')
        user_id = request.args.get('user_id')
        start_time = request.args.get('start_time')
        end_time = request.args.get('end_time')
        limit = int(request.args.get('limit', 100))
        
        # 解析時間
        if start_time:
            start_time = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
        if end_time:
            end_time = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        
        exceptions = ExceptionService.get_exceptions(
            severity=severity,
            status=status,
            user_id=user_id,
            start_time=start_time,
            end_time=end_time,
            limit=limit
        )
        
        return jsonify({
            'exceptions': exceptions,
            'count': len(exceptions)
        }), 200
        
    except Exception as e:
        logger.error(f"獲取異常列表時發生錯誤: {e}")
        return jsonify({'error': 'Server error during exceptions retrieval'}), 500

@exception_bp.route('/exceptions/summary', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def get_exception_summary():
    """獲取異常摘要"""
    try:
        hours = int(request.args.get('hours', 24))
        
        summary = ExceptionService.get_exception_summary(hours)
        if not summary:
            return jsonify({'error': '無法獲取異常摘要'}), 500
        
        return jsonify(summary), 200
        
    except Exception as e:
        logger.error(f"獲取異常摘要時發生錯誤: {e}")
        return jsonify({'error': 'Server error during exception summary retrieval'}), 500

@exception_bp.route('/exceptions/<int:exception_id>/status', methods=['PUT'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def update_exception_status(exception_id):
    """更新異常狀態"""
    try:
        data = request.get_json()
        status = data.get('status')
        user_id = request.user.id if hasattr(request, 'user') else None
        
        if not status:
            return jsonify({'error': '缺少狀態參數'}), 400
        
        if status not in ['new', 'investigating', 'resolved', 'ignored']:
            return jsonify({'error': '無效的狀態值'}), 400
        
        success = ExceptionService.update_exception_status(exception_id, status, user_id)
        
        if success:
            return jsonify({'message': f'異常狀態已更新為: {status}'}), 200
        else:
            return jsonify({'error': '異常不存在或更新失敗'}), 404
        
    except Exception as e:
        logger.error(f"更新異常狀態時發生錯誤: {e}")
        return jsonify({'error': 'Server error during exception status update'}), 500

@exception_bp.route('/exceptions/<int:exception_id>', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_exception_detail(exception_id):
    """獲取異常詳情"""
    try:
        exception = ExceptionLog.query.get(exception_id)
        if not exception:
            return jsonify({'error': '異常不存在'}), 404
        
        return jsonify(exception.to_dict()), 200
        
    except Exception as e:
        logger.error(f"獲取異常詳情時發生錯誤: {e}")
        return jsonify({'error': 'Server error during exception detail retrieval'}), 500

@exception_bp.route('/alert-rules', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def get_alert_rules():
    """獲取警報規則列表"""
    try:
        is_active = request.args.get('is_active')
        is_enabled = request.args.get('is_enabled')
        
        # 解析布爾值
        if is_active is not None:
            is_active = is_active.lower() == 'true'
        if is_enabled is not None:
            is_enabled = is_enabled.lower() == 'true'
        
        rules = ExceptionService.get_alert_rules(is_active=is_active, is_enabled=is_enabled)
        
        return jsonify({
            'alert_rules': rules,
            'count': len(rules)
        }), 200
        
    except Exception as e:
        logger.error(f"獲取警報規則時發生錯誤: {e}")
        return jsonify({'error': 'Server error during alert rules retrieval'}), 500

@exception_bp.route('/alert-rules', methods=['POST'])
@require_auth
@require_admin
@rate_limit(max_requests=20, window_seconds=60)
@log_request
def create_alert_rule():
    """創建警報規則"""
    try:
        data = request.get_json()
        
        required_fields = ['name', 'condition_type', 'condition_operator', 'condition_value']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'缺少必要參數: {field}'}), 400
        
        rule = ExceptionService.create_alert_rule(
            name=data['name'],
            description=data.get('description'),
            condition_type=data['condition_type'],
            condition_operator=data['condition_operator'],
            condition_value=data['condition_value'],
            time_window_minutes=data.get('time_window_minutes', 5),
            alert_channels=data.get('alert_channels', ['system']),
            alert_message_template=data.get('alert_message_template'),
            is_active=data.get('is_active', True)
        )
        
        if rule:
            return jsonify({
                'message': '警報規則創建成功',
                'rule': rule.to_dict()
            }), 201
        else:
            return jsonify({'error': '創建警報規則失敗'}), 500
        
    except Exception as e:
        logger.error(f"創建警報規則時發生錯誤: {e}")
        return jsonify({'error': 'Server error during alert rule creation'}), 500

@exception_bp.route('/alert-rules/<int:rule_id>', methods=['PUT'])
@require_auth
@require_admin
@rate_limit(max_requests=30, window_seconds=60)
@log_request
def update_alert_rule(rule_id):
    """更新警報規則"""
    try:
        data = request.get_json()
        
        # 過濾允許更新的字段
        allowed_fields = [
            'name', 'description', 'condition_type', 'condition_operator', 
            'condition_value', 'time_window_minutes', 'alert_channels', 
            'alert_message_template', 'is_active', 'is_enabled'
        ]
        
        update_data = {k: v for k, v in data.items() if k in allowed_fields}
        
        success = ExceptionService.update_alert_rule(rule_id, **update_data)
        
        if success:
            return jsonify({'message': '警報規則更新成功'}), 200
        else:
            return jsonify({'error': '警報規則不存在或更新失敗'}), 404
        
    except Exception as e:
        logger.error(f"更新警報規則時發生錯誤: {e}")
        return jsonify({'error': 'Server error during alert rule update'}), 500

@exception_bp.route('/alert-rules/<int:rule_id>', methods=['DELETE'])
@require_auth
@require_admin
@rate_limit(max_requests=10, window_seconds=60)
@log_request
def delete_alert_rule(rule_id):
    """刪除警報規則"""
    try:
        success = ExceptionService.delete_alert_rule(rule_id)
        
        if success:
            return jsonify({'message': '警報規則刪除成功'}), 200
        else:
            return jsonify({'error': '警報規則不存在或刪除失敗'}), 404
        
    except Exception as e:
        logger.error(f"刪除警報規則時發生錯誤: {e}")
        return jsonify({'error': 'Server error during alert rule deletion'}), 500

@exception_bp.route('/alerts', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_alerts():
    """獲取警報列表"""
    try:
        alert_type = request.args.get('alert_type')
        severity = request.args.get('severity')
        status = request.args.get('status')
        start_time = request.args.get('start_time')
        end_time = request.args.get('end_time')
        limit = int(request.args.get('limit', 100))
        
        # 解析時間
        if start_time:
            start_time = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
        if end_time:
            end_time = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        
        alerts = ExceptionService.get_alerts(
            alert_type=alert_type,
            severity=severity,
            status=status,
            start_time=start_time,
            end_time=end_time,
            limit=limit
        )
        
        return jsonify({
            'alerts': alerts,
            'count': len(alerts)
        }), 200
        
    except Exception as e:
        logger.error(f"獲取警報列表時發生錯誤: {e}")
        return jsonify({'error': 'Server error during alerts retrieval'}), 500

@exception_bp.route('/alerts/<int:alert_id>/status', methods=['PUT'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def update_alert_status(alert_id):
    """更新警報狀態"""
    try:
        data = request.get_json()
        status = data.get('status')
        user_id = request.user.id if hasattr(request, 'user') else None
        
        if not status:
            return jsonify({'error': '缺少狀態參數'}), 400
        
        if status not in ['active', 'acknowledged', 'resolved', 'dismissed']:
            return jsonify({'error': '無效的狀態值'}), 400
        
        success = ExceptionService.update_alert_status(alert_id, status, user_id)
        
        if success:
            return jsonify({'message': f'警報狀態已更新為: {status}'}), 200
        else:
            return jsonify({'error': '警報不存在或更新失敗'}), 404
        
    except Exception as e:
        logger.error(f"更新警報狀態時發生錯誤: {e}")
        return jsonify({'error': 'Server error during alert status update'}), 500

@exception_bp.route('/alerts/summary', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def get_alert_summary():
    """獲取警報摘要"""
    try:
        hours = int(request.args.get('hours', 24))
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        # 按嚴重程度統計
        severity_stats = db.session.query(
            Alert.severity,
            func.count(Alert.id).label('count')
        ).filter(
            and_(
                Alert.triggered_at >= start_time,
                Alert.triggered_at <= end_time
            )
        ).group_by(Alert.severity).all()
        
        # 按狀態統計
        status_stats = db.session.query(
            Alert.status,
            func.count(Alert.id).label('count')
        ).filter(
            and_(
                Alert.triggered_at >= start_time,
                Alert.triggered_at <= end_time
            )
        ).group_by(Alert.status).all()
        
        # 按類型統計
        type_stats = db.session.query(
            Alert.alert_type,
            func.count(Alert.id).label('count')
        ).filter(
            and_(
                Alert.triggered_at >= start_time,
                Alert.triggered_at <= end_time
            )
        ).group_by(Alert.alert_type).all()
        
        summary = {
            'period_hours': hours,
            'total_alerts': sum(stat.count for stat in severity_stats),
            'severity_distribution': {stat.severity: stat.count for stat in severity_stats},
            'status_distribution': {stat.status: stat.count for stat in status_stats},
            'type_distribution': {stat.alert_type: stat.count for stat in type_stats}
        }
        
        return jsonify(summary), 200
        
    except Exception as e:
        logger.error(f"獲取警報摘要時發生錯誤: {e}")
        return jsonify({'error': 'Server error during alert summary retrieval'}), 500

@exception_bp.route('/test-exception', methods=['POST'])
@require_auth
@require_admin
@rate_limit(max_requests=5, window_seconds=60)
@log_request
def test_exception():
    """測試異常記錄"""
    try:
        data = request.get_json()
        exception_type = data.get('exception_type', 'TestException')
        severity = data.get('severity', 'medium')
        message = data.get('message', '這是一個測試異常')
        
        # 創建測試異常
        class TestException(Exception):
            pass
        
        test_exc = TestException(message)
        
        # 記錄異常
        exception_log = ExceptionService.log_exception(
            exception=test_exc,
            severity=severity,
            user_id=request.user.id if hasattr(request, 'user') else None,
            request_info={
                'method': request.method,
                'url': request.url,
                'ip': request.remote_addr,
                'user_agent': request.headers.get('User-Agent')
            },
            tags=['test', 'exception']
        )
        
        if exception_log:
            return jsonify({
                'message': '測試異常已記錄',
                'exception': exception_log.to_dict()
            }), 200
        else:
            return jsonify({'error': '記錄測試異常失敗'}), 500
        
    except Exception as e:
        logger.error(f"測試異常記錄時發生錯誤: {e}")
        return jsonify({'error': 'Server error during test exception'}), 500 