from flask import Blueprint, request, jsonify
from services.order_service import OrderService
from middlewares.auth_middleware import require_auth, rate_limit, sanitize_input, log_request
from utils.logger import logger

order_bp = Blueprint('order_bp', __name__)

@order_bp.route('/create', methods=['POST'])
@require_auth
@rate_limit(max_requests=20, window_seconds=60)
@sanitize_input
@log_request
def create_order():
    """創建訂單"""
    try:
        user = request.current_user
        data = request.get_json()
        
        task_id = data.get('task_id')
        amount = data.get('amount', 0)
        description = data.get('description', '')
        shipping_address = data.get('shipping_address')
        contact_phone = data.get('contact_phone')
        
        if amount <= 0:
            return jsonify({'error': '訂單金額必須大於0'}), 400
        
        order = OrderService.create_order(
            user_id=user.id,
            task_id=task_id,
            amount=amount,
            description=description,
            shipping_address=shipping_address,
            contact_phone=contact_phone
        )
        
        logger.info(f"用戶 {user.id} 創建訂單成功，訂單號: {order.order_number}")
        return jsonify({
            'message': '訂單創建成功',
            'order': order.to_dict()
        }), 201
        
    except ValueError as e:
        logger.warning(f"創建訂單失敗：{e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"創建訂單時發生錯誤：{e}")
        return jsonify({'error': 'Server error during order creation'}), 500

@order_bp.route('/<int:order_id>', methods=['GET'])
@require_auth
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_order(order_id):
    """獲取訂單詳情"""
    try:
        user = request.current_user
        order = OrderService.get_order_by_id(order_id)
        
        if not order:
            return jsonify({'error': '訂單不存在'}), 404
        
        # 檢查權限（只能查看自己的訂單）
        if order.user_id != user.id and not user.is_admin:
            return jsonify({'error': '無權限查看此訂單'}), 403
        
        return jsonify({
            'order': order.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"獲取訂單詳情時發生錯誤：{e}")
        return jsonify({'error': 'Server error during order retrieval'}), 500

@order_bp.route('/number/<order_number>', methods=['GET'])
@rate_limit(max_requests=200, window_seconds=60)
@log_request
def get_order_by_number(order_number):
    """根據訂單號獲取訂單（公開接口）"""
    try:
        order = OrderService.get_order_by_number(order_number)
        
        if not order:
            return jsonify({'error': '訂單不存在'}), 404
        
        return jsonify({
            'order': order.to_dict()
        }), 200
        
    except Exception as e:
        logger.error(f"根據訂單號獲取訂單時發生錯誤：{e}")
        return jsonify({'error': 'Server error during order retrieval'}), 500

@order_bp.route('/user/orders', methods=['GET'])
@require_auth
def get_user_orders():
    """獲取用戶的所有訂單"""
    try:
        user = request.current_user
        orders = OrderService.get_user_orders(user.id)
        
        return jsonify({
            'orders': [order.to_dict() for order in orders]
        }), 200
        
    except Exception as e:
        logger.error(f"獲取用戶訂單時發生錯誤：{e}")
        return jsonify({'error': 'Server error during order listing'}), 500

@order_bp.route('/<int:order_id>/payment', methods=['POST'])
@require_auth
def create_payment(order_id):
    """創建支付"""
    try:
        user = request.current_user
        data = request.get_json()
        payment_method = data.get('payment_method')
        
        if not payment_method:
            return jsonify({'error': '支付方式不能為空'}), 400
        
        if payment_method not in ['wechat', 'alipay']:
            return jsonify({'error': '不支持的支付方式'}), 400
        
        # 檢查訂單權限
        order = OrderService.get_order_by_id(order_id)
        if not order:
            return jsonify({'error': '訂單不存在'}), 404
        
        if order.user_id != user.id and not user.is_admin:
            return jsonify({'error': '無權限操作此訂單'}), 403
        
        payment_data = OrderService.create_payment(order_id, payment_method)
        
        logger.info(f"用戶 {user.id} 為訂單 {order_id} 創建支付成功")
        return jsonify({
            'message': '支付創建成功',
            'payment': payment_data
        }), 200
        
    except ValueError as e:
        logger.warning(f"創建支付失敗：{e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"創建支付時發生錯誤：{e}")
        return jsonify({'error': 'Server error during payment creation'}), 500

@order_bp.route('/<int:order_id>/verify', methods=['POST'])
@require_auth
def verify_payment(order_id):
    """驗證支付"""
    try:
        user = request.current_user
        data = request.get_json()
        payment_method = data.get('payment_method')
        payment_id = data.get('payment_id')
        
        if not payment_method or not payment_id:
            return jsonify({'error': '支付方式和支付ID不能為空'}), 400
        
        # 檢查訂單權限
        order = OrderService.get_order_by_id(order_id)
        if not order:
            return jsonify({'error': '訂單不存在'}), 404
        
        if order.user_id != user.id and not user.is_admin:
            return jsonify({'error': '無權限操作此訂單'}), 403
        
        payment_result = OrderService.verify_payment(payment_id, payment_method)
        
        logger.info(f"用戶 {user.id} 驗證訂單 {order_id} 支付成功")
        return jsonify({
            'message': '支付驗證成功',
            'payment_result': payment_result
        }), 200
        
    except ValueError as e:
        logger.warning(f"驗證支付失敗：{e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"驗證支付時發生錯誤：{e}")
        return jsonify({'error': 'Server error during payment verification'}), 500

@order_bp.route('/webhook/wechat', methods=['POST'])
def wechat_webhook():
    """微信支付回調"""
    try:
        # 實際實現需要驗證微信簽名
        payment_data = request.get_json()
        
        success = OrderService.process_webhook(payment_data, 'wechat')
        
        if success:
            return jsonify({'message': 'Webhook processed successfully'}), 200
        else:
            return jsonify({'error': 'Webhook processing failed'}), 400
            
    except Exception as e:
        logger.error(f"處理微信支付回調時發生錯誤：{e}")
        return jsonify({'error': 'Server error during webhook processing'}), 500

@order_bp.route('/webhook/alipay', methods=['POST'])
def alipay_webhook():
    """支付寶支付回調"""
    try:
        # 實際實現需要驗證支付寶簽名
        payment_data = request.get_json()
        
        success = OrderService.process_webhook(payment_data, 'alipay')
        
        if success:
            return jsonify({'message': 'Webhook processed successfully'}), 200
        else:
            return jsonify({'error': 'Webhook processing failed'}), 400
            
    except Exception as e:
        logger.error(f"處理支付寶支付回調時發生錯誤：{e}")
        return jsonify({'error': 'Server error during webhook processing'}), 500
