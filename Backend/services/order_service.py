import requests
import json
from models.order_model import Order
from models.user_model import User
from models.task_model import Task
from models.base import db
from services.notification_service import NotificationService
from utils.logger import logger
from config.config import Config
from datetime import datetime
import uuid

class OrderService:
    
    @staticmethod
    def create_order(user_id, task_id=None, amount=0, description="", shipping_address=None, contact_phone=None):
        """創建訂單"""
        try:
            # 驗證用戶
            user = User.query.get(user_id)
            if not user:
                raise ValueError("用戶不存在")
            
            # 驗證任務（如果提供）
            if task_id:
                task = Task.query.get(task_id)
                if not task:
                    raise ValueError("任務不存在")
            
            order = Order(
                user_id=user_id,
                task_id=task_id,
                amount=amount,
                description=description,
                shipping_address=shipping_address,
                contact_phone=contact_phone
            )
            
            db.session.add(order)
            db.session.commit()
            
            logger.info(f"訂單創建成功，訂單號: {order.order_number}")
            return order
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"創建訂單失敗：{e}")
            raise
    
    @staticmethod
    def get_order_by_id(order_id):
        """根據ID獲取訂單"""
        return Order.query.get(order_id)
    
    @staticmethod
    def get_order_by_number(order_number):
        """根據訂單號獲取訂單"""
        return Order.query.filter_by(order_number=order_number).first()
    
    @staticmethod
    def get_user_orders(user_id):
        """獲取用戶的所有訂單"""
        return Order.query.filter_by(user_id=user_id).order_by(Order.created_at.desc()).all()
    
    @staticmethod
    def update_order_status(order_id, status, payment_status=None, payment_id=None):
        """更新訂單狀態"""
        try:
            order = Order.query.get(order_id)
            if not order:
                raise ValueError("訂單不存在")
            
            order.status = status
            if payment_status:
                order.payment_status = payment_status
            if payment_id:
                order.payment_id = payment_id
            if payment_status == 'paid':
                order.paid_at = datetime.utcnow()
            
            db.session.commit()
            
            # 發送支付狀態通知
            if payment_status and order.user_id:
                NotificationService.create_payment_notification(
                    order.user_id, order_id, payment_status, order.amount
                )
            
            logger.info(f"訂單狀態更新成功，訂單號: {order.order_number}, 狀態: {status}")
            return order
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"更新訂單狀態失敗：{e}")
            raise
    
    @staticmethod
    def create_payment(order_id, payment_method):
        """創建支付"""
        try:
            order = Order.query.get(order_id)
            if not order:
                raise ValueError("訂單不存在")
            
            if order.payment_status == 'paid':
                raise ValueError("訂單已支付")
            
            # 根據支付方式創建支付
            if payment_method == 'wechat':
                payment_data = OrderService._create_wechat_payment(order)
            elif payment_method == 'alipay':
                payment_data = OrderService._create_alipay_payment(order)
            else:
                raise ValueError("不支持的支付方式")
            
            # 更新訂單支付信息
            order.payment_method = payment_method
            order.payment_id = payment_data.get('payment_id')
            
            db.session.commit()
            
            logger.info(f"支付創建成功，訂單號: {order.order_number}, 支付方式: {payment_method}")
            return payment_data
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"創建支付失敗：{e}")
            raise
    
    @staticmethod
    def verify_payment(payment_id, payment_method):
        """驗證支付"""
        try:
            if payment_method == 'wechat':
                return OrderService._verify_wechat_payment(payment_id)
            elif payment_method == 'alipay':
                return OrderService._verify_alipay_payment(payment_id)
            else:
                raise ValueError("不支持的支付方式")
                
        except Exception as e:
            logger.error(f"驗證支付失敗：{e}")
            raise
    
    @staticmethod
    def process_webhook(payment_data, payment_method):
        """處理支付回調"""
        try:
            payment_id = payment_data.get('payment_id')
            payment_status = payment_data.get('status')
            
            # 查找對應的訂單
            order = Order.query.filter_by(payment_id=payment_id).first()
            if not order:
                logger.warning(f"未找到對應的訂單，支付ID: {payment_id}")
                return False
            
            # 更新訂單狀態
            if payment_status == 'paid':
                OrderService.update_order_status(
                    order.id, 
                    'paid', 
                    'paid', 
                    payment_id
                )
                
                # 如果訂單關聯了任務，更新任務狀態
                if order.task_id:
                    task = Task.query.get(order.task_id)
                    if task:
                        task.status = 'paid'
                        db.session.commit()
                        logger.info(f"任務狀態更新為已支付，任務ID: {task.id}")
                
                logger.info(f"支付成功，訂單號: {order.order_number}")
                return True
            else:
                OrderService.update_order_status(
                    order.id, 
                    'cancelled', 
                    'failed', 
                    payment_id
                )
                logger.warning(f"支付失敗，訂單號: {order.order_number}")
                return False
                
        except Exception as e:
            logger.error(f"處理支付回調失敗：{e}")
            return False
    
    @staticmethod
    def _create_wechat_payment(order):
        """創建微信支付（簡化實現）"""
        # 實際實現需要調用微信支付API
        # https://pay.weixin.qq.com/wiki/doc/apiv3/index.html
        payment_id = f"wx_{uuid.uuid4().hex[:16]}"
        return {
            'payment_id': payment_id,
            'qr_code': f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={payment_id}",
            'amount': float(order.amount),
            'currency': order.currency
        }
    
    @staticmethod
    def _create_alipay_payment(order):
        """創建支付寶支付（簡化實現）"""
        # 實際實現需要調用支付寶API
        # https://opendocs.alipay.com/open/270/105899/
        payment_id = f"ali_{uuid.uuid4().hex[:16]}"
        return {
            'payment_id': payment_id,
            'qr_code': f"https://api.qrserver.com/v1/create-qr-code/?size=200x200&data={payment_id}",
            'amount': float(order.amount),
            'currency': order.currency
        }
    
    @staticmethod
    def _verify_wechat_payment(payment_id):
        """驗證微信支付（簡化實現）"""
        # 實際實現需要調用微信支付API驗證
        return {
            'payment_id': payment_id,
            'status': 'paid',  # 簡化實現，實際需要驗證
            'amount': 0,
            'currency': 'CNY'
        }
    
    @staticmethod
    def _verify_alipay_payment(payment_id):
        """驗證支付寶支付（簡化實現）"""
        # 實際實現需要調用支付寶API驗證
        return {
            'payment_id': payment_id,
            'status': 'paid',  # 簡化實現，實際需要驗證
            'amount': 0,
            'currency': 'CNY'
        }
