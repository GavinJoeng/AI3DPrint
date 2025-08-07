from datetime import datetime, timedelta
from sqlalchemy import func, desc
from models.user_model import User
from models.task_model import Task
from models.order_model import Order
from models.printer_model import Printer
from models.notification_model import Notification
from models.base import db
from utils.logger import logger


class AdminService:
    """管理員服務"""

    @staticmethod
    def get_dashboard_stats():
        """獲取儀表板統計數據"""
        try:
            # 用戶統計
            total_users = User.query.count()
            active_users = User.query.filter_by(is_active=True).count()
            guest_users = User.query.filter_by(is_guest=True).count()
            admin_users = User.query.filter_by(is_admin=True).count()

            # 任務統計
            total_tasks = Task.query.count()
            completed_tasks = Task.query.filter_by(status='completed').count()
            failed_tasks = Task.query.filter_by(status='failed').count()
            processing_tasks = Task.query.filter(
                Task.status.in_(['ai_processing', 'converting', 'printing'])
            ).count()

            # 訂單統計
            total_orders = Order.query.count()
            paid_orders = Order.query.filter_by(payment_status='paid').count()
            pending_orders = Order.query.filter_by(payment_status='pending').count()
            total_revenue = db.session.query(func.sum(Order.amount)).filter_by(payment_status='paid').scalar() or 0

            # 打印機統計
            total_printers = Printer.query.count()
            online_printers = Printer.query.filter_by(status='online').count()
            printing_printers = Printer.query.filter_by(status='printing').count()

            # 通知統計
            total_notifications = Notification.query.count()
            unread_notifications = Notification.query.filter_by(status='unread').count()

            # 今日統計
            today = datetime.utcnow().date()
            today_tasks = Task.query.filter(
                func.date(Task.created_at) == today
            ).count()
            today_orders = Order.query.filter(
                func.date(Order.created_at) == today
            ).count()
            today_revenue = db.session.query(func.sum(Order.amount)).filter(
                Order.payment_status == 'paid',
                func.date(Order.paid_at) == today
            ).scalar() or 0

            return {
                'users': {
                    'total': total_users,
                    'active': active_users,
                    'guest': guest_users,
                    'admin': admin_users
                },
                'tasks': {
                    'total': total_tasks,
                    'completed': completed_tasks,
                    'failed': failed_tasks,
                    'processing': processing_tasks
                },
                'orders': {
                    'total': total_orders,
                    'paid': paid_orders,
                    'pending': pending_orders,
                    'total_revenue': float(total_revenue)
                },
                'printers': {
                    'total': total_printers,
                    'online': online_printers,
                    'printing': printing_printers
                },
                'notifications': {
                    'total': total_notifications,
                    'unread': unread_notifications
                },
                'today': {
                    'tasks': today_tasks,
                    'orders': today_orders,
                    'revenue': float(today_revenue)
                }
            }

        except Exception as e:
            logger.error(f"獲取儀表板統計失敗: {e}")
            return None

    @staticmethod
    def get_user_list(page=1, per_page=20, search=None, status=None):
        """獲取用戶列表"""
        try:
            query = User.query

            if search:
                query = query.filter(
                    User.username.contains(search) |
                    User.email.contains(search) |
                    User.phone.contains(search)
                )

            if status:
                if status == 'active':
                    query = query.filter_by(is_active=True)
                elif status == 'inactive':
                    query = query.filter_by(is_active=False)
                elif status == 'guest':
                    query = query.filter_by(is_guest=True)
                elif status == 'admin':
                    query = query.filter_by(is_admin=True)

            total = query.count()
            users = query.order_by(desc(User.created_at)).offset((page - 1) * per_page).limit(per_page).all()

            return {
                'users': [user.to_dict() for user in users],
                'total': total,
                'page': page,
                'per_page': per_page,
                'pages': (total + per_page - 1) // per_page
            }

        except Exception as e:
            logger.error(f"獲取用戶列表失敗: {e}")
            return None

    @staticmethod
    def update_user_status(user_id, is_active=None, is_admin=None):
        """更新用戶狀態"""
        try:
            user = User.query.get(user_id)
            if not user:
                raise ValueError("用戶不存在")

            if is_active is not None:
                user.is_active = is_active
            if is_admin is not None:
                user.is_admin = is_admin

            user.updated_at = datetime.utcnow()
            db.session.commit()

            logger.info(f"用戶狀態更新成功: {user_id}")
            return user

        except Exception as e:
            db.session.rollback()
            logger.error(f"更新用戶狀態失敗: {e}")
            raise

    @staticmethod
    def delete_user(user_id):
        """刪除用戶"""
        try:
            user = User.query.get(user_id)
            if not user:
                raise ValueError("用戶不存在")

            if user.is_admin:
                raise ValueError("不能刪除管理員用戶")

            # 檢查是否有未完成的任務
            active_tasks = Task.query.filter_by(user_id=user_id, status='uploaded').count()
            if active_tasks > 0:
                raise ValueError("用戶有未完成的任務，無法刪除")

            db.session.delete(user)
            db.session.commit()

            logger.info(f"用戶刪除成功: {user_id}")
            return True

        except Exception as e:
            db.session.rollback()
            logger.error(f"刪除用戶失敗: {e}")
            raise

    @staticmethod
    def get_task_list(page=1, per_page=20, status=None, user_id=None, date_from=None, date_to=None):
        """獲取任務列表"""
        try:
            query = Task.query

            if status:
                query = query.filter_by(status=status)
            if user_id:
                query = query.filter_by(user_id=user_id)
            if date_from:
                query = query.filter(Task.created_at >= date_from)
            if date_to:
                query = query.filter(Task.created_at <= date_to)

            total = query.count()
            tasks = query.order_by(desc(Task.created_at)).offset((page - 1) * per_page).limit(per_page).all()

            return {
                'tasks': [task.to_dict() for task in tasks],
                'total': total,
                'page': page,
                'per_page': per_page,
                'pages': (total + per_page - 1) // per_page
            }

        except Exception as e:
            logger.error(f"獲取任務列表失敗: {e}")
            return None

    @staticmethod
    def update_task_status(task_id, status, error_message=None):
        """更新任務狀態"""
        try:
            task = Task.query.get(task_id)
            if not task:
                raise ValueError("任務不存在")

            task.status = status
            task.updated_at = datetime.utcnow()

            if error_message:
                task.error_message = error_message
                task.last_error_at = datetime.utcnow()

            db.session.commit()

            logger.info(f"任務狀態更新成功: {task_id} -> {status}")
            return task

        except Exception as e:
            db.session.rollback()
            logger.error(f"更新任務狀態失敗: {e}")
            raise

    @staticmethod
    def get_order_list(page=1, per_page=20, status=None, payment_status=None, date_from=None, date_to=None):
        """獲取訂單列表"""
        try:
            query = Order.query

            if status:
                query = query.filter_by(status=status)
            if payment_status:
                query = query.filter_by(payment_status=payment_status)
            if date_from:
                query = query.filter(Order.created_at >= date_from)
            if date_to:
                query = query.filter(Order.created_at <= date_to)

            total = query.count()
            orders = query.order_by(desc(Order.created_at)).offset((page - 1) * per_page).limit(per_page).all()

            return {
                'orders': [order.to_dict() for order in orders],
                'total': total,
                'page': page,
                'per_page': per_page,
                'pages': (total + per_page - 1) // per_page
            }

        except Exception as e:
            logger.error(f"獲取訂單列表失敗: {e}")
            return None

    @staticmethod
    def get_printer_list(page=1, per_page=20, status=None):
        """獲取打印機列表"""
        try:
            query = Printer.query

            if status:
                query = query.filter_by(status=status)

            total = query.count()
            printers = query.order_by(desc(Printer.created_at)).offset((page - 1) * per_page).limit(per_page).all()

            return {
                'printers': [printer.to_dict() for printer in printers],
                'total': total,
                'page': page,
                'per_page': per_page,
                'pages': (total + per_page - 1) // per_page
            }

        except Exception as e:
            logger.error(f"獲取打印機列表失敗: {e}")
            return None

    @staticmethod
    def get_system_logs(page=1, per_page=50, level=None, date_from=None, date_to=None):
        """獲取系統日誌"""
        try:
            # 這裡應該從實際的日誌系統獲取數據
            # 暫時返回模擬數據
            logs = [
                {
                    'timestamp': datetime.utcnow().isoformat(),
                    'level': 'INFO',
                    'message': '系統運行正常',
                    'module': 'admin_service'
                }
            ]

            return {
                'logs': logs,
                'total': len(logs),
                'page': page,
                'per_page': per_page,
                'pages': 1
            }

        except Exception as e:
            logger.error(f"獲取系統日誌失敗: {e}")
            return None

    @staticmethod
    def get_revenue_stats(days=30):
        """獲取收入統計"""
        try:
            end_date = datetime.utcnow()
            start_date = end_date - timedelta(days=days)

            # 按日期分組的收入統計
            revenue_data = db.session.query(
                func.date(Order.paid_at).label('date'),
                func.sum(Order.amount).label('revenue'),
                func.count(Order.id).label('orders')
            ).filter(
                Order.payment_status == 'paid',
                Order.paid_at >= start_date,
                Order.paid_at <= end_date
            ).group_by(func.date(Order.paid_at)).all()

            # 支付方式統計
            payment_methods = db.session.query(
                Order.payment_method,
                func.sum(Order.amount).label('revenue'),
                func.count(Order.id).label('orders')
            ).filter(
                Order.payment_status == 'paid',
                Order.paid_at >= start_date,
                Order.paid_at <= end_date
            ).group_by(Order.payment_method).all()

            return {
                'daily_revenue': [
                    {
                        'date': str(item.date),
                        'revenue': float(item.revenue),
                        'orders': item.orders
                    }
                    for item in revenue_data
                ],
                'payment_methods': [
                    {
                        'method': item.payment_method,
                        'revenue': float(item.revenue),
                        'orders': item.orders
                    }
                    for item in payment_methods
                ]
            }

        except Exception as e:
            logger.error(f"獲取收入統計失敗: {e}")
            return None

    @staticmethod
    def send_system_notification(title, message, user_ids=None, notification_type='system'):
        """發送系統通知"""
        try:
            from services.notification_service import NotificationService

            if user_ids:
                # 發送給指定用戶
                for user_id in user_ids:
                    NotificationService.create_notification(
                        user_id=user_id,
                        title=title,
                        message=message,
                        notification_type=notification_type,
                        priority='high',
                        is_push=True,
                        is_email=True
                    )
            else:
                # 發送給所有活躍用戶
                active_users = User.query.filter_by(is_active=True).all()
                for user in active_users:
                    NotificationService.create_notification(
                        user_id=user.id,
                        title=title,
                        message=message,
                        notification_type=notification_type,
                        priority='high',
                        is_push=True,
                        is_email=True
                    )

            logger.info(f"系統通知發送成功: {title}")
            return True

        except Exception as e:
            logger.error(f"發送系統通知失敗: {e}")
            raise
