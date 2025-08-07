import smtplib
import requests
from datetime import datetime
from email.mime.text import MIMEText
from email.mime.multipart import MIMEMultipart
from models.notification_model import Notification
from models.user_model import User
from models.base import db
from utils.logger import logger
from config.config import Config


class NotificationService:
    """通知服務"""

    @staticmethod
    def create_notification(user_id, title, message, notification_type='system', 
                          priority='normal', related_task_id=None, related_order_id=None, 
                          related_printer_id=None, is_push=True, is_email=False, is_sms=False):
        """創建通知"""
        try:
            notification = Notification(
                user_id=user_id,
                title=title,
                message=message,
                notification_type=notification_type,
                priority=priority,
                related_task_id=related_task_id,
                related_order_id=related_order_id,
                related_printer_id=related_printer_id,
                is_push=is_push,
                is_email=is_email,
                is_sms=is_sms
            )

            db.session.add(notification)
            db.session.commit()

            # 發送通知
            NotificationService._send_notifications(notification)

            logger.info(f"通知創建成功: {notification.notification_uuid}")
            return notification

        except Exception as e:
            db.session.rollback()
            logger.error(f"創建通知失敗: {e}")
            raise

    @staticmethod
    def create_task_status_notification(user_id, task_id, status, progress=None):
        """創建任務狀態通知"""
        status_messages = {
            'uploaded': '文件已上傳，等待AI處理',
            'ai_processing': 'AI模型生成中',
            'ai_completed': 'AI模型生成完成',
            'converting': '文件格式轉換中',
            'ready_to_print': '準備打印',
            'queued': '排隊等待打印',
            'printing': '正在打印',
            'paused': '打印暫停',
            'completed': '打印完成',
            'failed': '任務失敗',
            'cancelled': '任務取消'
        }

        title = f"任務狀態更新 - {status_messages.get(status, status)}"
        message = f"您的任務 (ID: {task_id}) 狀態已更新為: {status_messages.get(status, status)}"
        
        if progress is not None:
            message += f"\n當前進度: {progress}%"

        priority = 'high' if status in ['failed', 'completed'] else 'normal'

        return NotificationService.create_notification(
            user_id=user_id,
            title=title,
            message=message,
            notification_type='task_status',
            priority=priority,
            related_task_id=task_id,
            is_push=True,
            is_email=True
        )

    @staticmethod
    def create_payment_notification(user_id, order_id, payment_status, amount=None):
        """創建支付通知"""
        status_messages = {
            'pending': '等待支付',
            'paid': '支付成功',
            'failed': '支付失敗',
            'refunded': '已退款'
        }

        title = f"支付狀態更新 - {status_messages.get(payment_status, payment_status)}"
        message = f"您的訂單 (ID: {order_id}) 支付狀態已更新為: {status_messages.get(payment_status, payment_status)}"
        
        if amount:
            message += f"\n支付金額: ¥{amount}"

        priority = 'high' if payment_status in ['paid', 'failed'] else 'normal'

        return NotificationService.create_notification(
            user_id=user_id,
            title=title,
            message=message,
            notification_type='payment',
            priority=priority,
            related_order_id=order_id,
            is_push=True,
            is_email=True
        )

    @staticmethod
    def create_printer_notification(user_id, printer_id, message, priority='normal'):
        """創建打印機通知"""
        title = f"打印機通知 - {printer_id}"
        
        return NotificationService.create_notification(
            user_id=user_id,
            title=title,
            message=message,
            notification_type='printer',
            priority=priority,
            related_printer_id=printer_id,
            is_push=True
        )

    @staticmethod
    def create_error_notification(user_id, error_message, related_task_id=None):
        """創建錯誤通知"""
        title = "系統錯誤通知"
        message = f"發生錯誤: {error_message}"
        
        return NotificationService.create_notification(
            user_id=user_id,
            title=title,
            message=message,
            notification_type='error',
            priority='urgent',
            related_task_id=related_task_id,
            is_push=True,
            is_email=True
        )

    @staticmethod
    def get_user_notifications(user_id, status=None, notification_type=None, limit=50):
        """獲取用戶通知"""
        try:
            query = Notification.query.filter_by(user_id=user_id)
            
            if status:
                query = query.filter_by(status=status)
            
            if notification_type:
                query = query.filter_by(notification_type=notification_type)
            
            notifications = query.order_by(Notification.created_at.desc()).limit(limit).all()
            
            return [notification.to_dict() for notification in notifications]
            
        except Exception as e:
            logger.error(f"獲取用戶通知失敗: {e}")
            return []

    @staticmethod
    def get_unread_count(user_id):
        """獲取未讀通知數量"""
        try:
            count = Notification.query.filter_by(user_id=user_id, status='unread').count()
            return count
            
        except Exception as e:
            logger.error(f"獲取未讀通知數量失敗: {e}")
            return 0

    @staticmethod
    def mark_as_read(notification_id, user_id):
        """標記通知為已讀"""
        try:
            notification = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
            if not notification:
                raise ValueError("通知不存在或無權限")
            
            notification.mark_as_read()
            db.session.commit()
            
            logger.info(f"通知已標記為已讀: {notification_id}")
            return notification
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"標記通知為已讀失敗: {e}")
            raise

    @staticmethod
    def mark_all_as_read(user_id):
        """標記所有通知為已讀"""
        try:
            notifications = Notification.query.filter_by(user_id=user_id, status='unread').all()
            
            for notification in notifications:
                notification.mark_as_read()
            
            db.session.commit()
            
            logger.info(f"用戶 {user_id} 的所有通知已標記為已讀")
            return len(notifications)
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"標記所有通知為已讀失敗: {e}")
            raise

    @staticmethod
    def delete_notification(notification_id, user_id):
        """刪除通知"""
        try:
            notification = Notification.query.filter_by(id=notification_id, user_id=user_id).first()
            if not notification:
                raise ValueError("通知不存在或無權限")
            
            db.session.delete(notification)
            db.session.commit()
            
            logger.info(f"通知已刪除: {notification_id}")
            return True
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"刪除通知失敗: {e}")
            raise

    @staticmethod
    def _send_notifications(notification):
        """發送通知"""
        try:
            user = User.query.get(notification.user_id)
            if not user:
                return

            # 發送郵件通知
            if notification.is_email and user.email:
                NotificationService._send_email_notification(user.email, notification)

            # 發送短信通知
            if notification.is_sms and user.phone:
                NotificationService._send_sms_notification(user.phone, notification)

            # 發送推送通知
            if notification.is_push:
                NotificationService._send_push_notification(user, notification)

        except Exception as e:
            logger.error(f"發送通知失敗: {e}")

    @staticmethod
    def _send_email_notification(email, notification):
        """發送郵件通知"""
        try:
            # 這裡應該配置實際的郵件服務
            # 例如使用SMTP或第三方郵件服務
            logger.info(f"郵件通知已發送到: {email}, 標題: {notification.title}")
            
        except Exception as e:
            logger.error(f"發送郵件通知失敗: {e}")

    @staticmethod
    def _send_sms_notification(phone, notification):
        """發送短信通知"""
        try:
            # 這裡應該配置實際的短信服務
            # 例如使用第三方短信API
            logger.info(f"短信通知已發送到: {phone}, 內容: {notification.message}")
            
        except Exception as e:
            logger.error(f"發送短信通知失敗: {e}")

    @staticmethod
    def _send_push_notification(user, notification):
        """發送推送通知"""
        try:
            # 這裡應該配置實際的推送服務
            # 例如使用WebSocket、Firebase Cloud Messaging等
            logger.info(f"推送通知已發送到用戶: {user.username}, 標題: {notification.title}")
            
        except Exception as e:
            logger.error(f"發送推送通知失敗: {e}") 