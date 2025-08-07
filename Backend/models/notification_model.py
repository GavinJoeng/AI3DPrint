from .base import db
from datetime import datetime
import uuid


class Notification(db.Model):
    __tablename__ = 'notifications'

    id = db.Column(db.Integer, primary_key=True)
    notification_uuid = db.Column(db.String(36), unique=True, default=lambda: str(uuid.uuid4()))

    # 通知基本信息
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    title = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)
    notification_type = db.Column(db.Enum(
        'task_status',      # 任務狀態更新
        'payment',          # 支付相關
        'system',           # 系統通知
        'printer',          # 打印機相關
        'error',            # 錯誤通知
        'success'           # 成功通知
    ), default='system', nullable=False)

    # 通知狀態
    status = db.Column(db.Enum(
        'unread',   # 未讀
        'read',     # 已讀
        'archived'  # 已歸檔
    ), default='unread', nullable=False)

    # 通知優先級
    priority = db.Column(db.Enum(
        'low',      # 低優先級
        'normal',   # 普通優先級
        'high',     # 高優先級
        'urgent'    # 緊急
    ), default='normal', nullable=False)

    # 相關實體
    related_task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=True)
    related_order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=True)
    related_printer_id = db.Column(db.String(64), nullable=True)

    # 通知設置
    is_push = db.Column(db.Boolean, default=True)  # 是否推送通知
    is_email = db.Column(db.Boolean, default=False)  # 是否發送郵件
    is_sms = db.Column(db.Boolean, default=False)  # 是否發送短信

    # 時間戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    read_at = db.Column(db.DateTime, nullable=True)
    archived_at = db.Column(db.DateTime, nullable=True)

    # 關聯
    user = db.relationship('User', foreign_keys=[user_id])
    related_task = db.relationship('Task', foreign_keys=[related_task_id])
    related_order = db.relationship('Order', foreign_keys=[related_order_id])

    def __repr__(self):
        return f'<Notification {self.notification_uuid}>'

    def to_dict(self):
        """轉換為字典格式"""
        return {
            'id': self.id,
            'notification_uuid': self.notification_uuid,
            'user_id': self.user_id,
            'title': self.title,
            'message': self.message,
            'notification_type': self.notification_type,
            'status': self.status,
            'priority': self.priority,
            'related_task_id': self.related_task_id,
            'related_order_id': self.related_order_id,
            'related_printer_id': self.related_printer_id,
            'is_push': self.is_push,
            'is_email': self.is_email,
            'is_sms': self.is_sms,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'read_at': self.read_at.isoformat() if self.read_at else None,
            'archived_at': self.archived_at.isoformat() if self.archived_at else None
        }

    def mark_as_read(self):
        """標記為已讀"""
        self.status = 'read'
        self.read_at = datetime.utcnow()

    def mark_as_archived(self):
        """標記為已歸檔"""
        self.status = 'archived'
        self.archived_at = datetime.utcnow() 