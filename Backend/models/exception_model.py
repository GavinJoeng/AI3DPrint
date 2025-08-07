from .base import db
from datetime import datetime
import uuid


class ExceptionLog(db.Model):
    """異常日誌模型"""
    __tablename__ = 'exception_logs'

    id = db.Column(db.Integer, primary_key=True)
    exception_uuid = db.Column(db.String(36), unique=True, default=lambda: str(uuid.uuid4()))

    # 異常基本信息
    exception_type = db.Column(db.String(255), nullable=False)  # 異常類型
    exception_message = db.Column(db.Text, nullable=False)      # 異常消息
    exception_traceback = db.Column(db.Text, nullable=True)     # 堆棧跟踪

    # 異常嚴重程度
    severity = db.Column(db.Enum(
        'low',      # 低 - 不影響功能
        'medium',   # 中 - 部分功能受影響
        'high',     # 高 - 功能受影響
        'critical'  # 嚴重 - 系統崩潰
    ), nullable=False, default='medium')

    # 異常狀態
    status = db.Column(db.Enum(
        'new',      # 新發現
        'investigating',  # 調查中
        'resolved', # 已解決
        'ignored'   # 已忽略
    ), nullable=False, default='new')

    # 相關實體
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=True)
    printer_id = db.Column(db.String(64), nullable=True)

    # 請求信息
    request_method = db.Column(db.String(10), nullable=True)
    request_url = db.Column(db.String(500), nullable=True)
    request_ip = db.Column(db.String(45), nullable=True)
    user_agent = db.Column(db.String(500), nullable=True)

    # 額外信息
    exception_data = db.Column(db.JSON, nullable=True)  # 額外的異常信息
    tags = db.Column(db.JSON, nullable=True)      # 標籤，用於分類

    # 時間戳
    occurred_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    resolved_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 關聯
    user = db.relationship('User', foreign_keys=[user_id])
    task = db.relationship('Task', foreign_keys=[task_id])
    order = db.relationship('Order', foreign_keys=[order_id])

    def __repr__(self):
        return f'<ExceptionLog {self.exception_type}: {self.exception_message[:50]}...>'

    def to_dict(self):
        """轉換為字典格式"""
        return {
            'id': self.id,
            'exception_uuid': self.exception_uuid,
            'exception_type': self.exception_type,
            'exception_message': self.exception_message,
            'exception_traceback': self.exception_traceback,
            'severity': self.severity,
            'status': self.status,
            'user_id': self.user_id,
            'task_id': self.task_id,
            'order_id': self.order_id,
            'printer_id': self.printer_id,
            'request_method': self.request_method,
            'request_url': self.request_url,
            'request_ip': self.request_ip,
            'user_agent': self.user_agent,
            'metadata': self.exception_data,
            'tags': self.tags,
            'occurred_at': self.occurred_at.isoformat() if self.occurred_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def mark_as_resolved(self):
        """標記為已解決"""
        self.status = 'resolved'
        self.resolved_at = datetime.utcnow()

    def mark_as_ignored(self):
        """標記為已忽略"""
        self.status = 'ignored'
        self.resolved_at = datetime.utcnow()


class AlertRule(db.Model):
    """警報規則模型"""
    __tablename__ = 'alert_rules'

    id = db.Column(db.Integer, primary_key=True)
    rule_uuid = db.Column(db.String(36), unique=True, default=lambda: str(uuid.uuid4()))

    # 規則基本信息
    name = db.Column(db.String(255), nullable=False)
    description = db.Column(db.Text, nullable=True)

    # 規則條件
    condition_type = db.Column(db.Enum(
        'exception_count',     # 異常數量
        'error_rate',          # 錯誤率
        'response_time',       # 響應時間
        'system_performance',  # 系統性能
        'custom_metric'        # 自定義指標
    ), nullable=False)

    condition_operator = db.Column(db.Enum(
        'greater_than',    # 大於
        'less_than',       # 小於
        'equals',          # 等於
        'contains',        # 包含
        'regex_match'      # 正則匹配
    ), nullable=False)

    condition_value = db.Column(db.String(255), nullable=False)  # 條件值

    # 時間窗口
    time_window_minutes = db.Column(db.Integer, default=5)  # 時間窗口（分鐘）

    # 警報設置
    alert_channels = db.Column(db.JSON, nullable=True)  # 警報渠道：email, sms, webhook等
    alert_message_template = db.Column(db.Text, nullable=True)  # 警報消息模板

    # 規則狀態
    is_active = db.Column(db.Boolean, default=True)
    is_enabled = db.Column(db.Boolean, default=True)

    # 額外設置
    rule_data = db.Column(db.JSON, nullable=True)
    tags = db.Column(db.JSON, nullable=True)

    # 時間戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<AlertRule {self.name}: {self.condition_type}>'

    def to_dict(self):
        """轉換為字典格式"""
        return {
            'id': self.id,
            'rule_uuid': self.rule_uuid,
            'name': self.name,
            'description': self.description,
            'condition_type': self.condition_type,
            'condition_operator': self.condition_operator,
            'condition_value': self.condition_value,
            'time_window_minutes': self.time_window_minutes,
            'alert_channels': self.alert_channels,
            'alert_message_template': self.alert_message_template,
            'is_active': self.is_active,
            'is_enabled': self.is_enabled,
            'metadata': self.rule_data,
            'tags': self.tags,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }


class Alert(db.Model):
    """警報模型"""
    __tablename__ = 'alerts'

    id = db.Column(db.Integer, primary_key=True)
    alert_uuid = db.Column(db.String(36), unique=True, default=lambda: str(uuid.uuid4()))

    # 警報基本信息
    alert_type = db.Column(db.Enum(
        'exception',        # 異常警報
        'performance',      # 性能警報
        'system',          # 系統警報
        'security',        # 安全警報
        'custom'           # 自定義警報
    ), nullable=False)

    title = db.Column(db.String(255), nullable=False)
    message = db.Column(db.Text, nullable=False)

    # 警報嚴重程度
    severity = db.Column(db.Enum(
        'info',     # 信息
        'warning',  # 警告
        'error',    # 錯誤
        'critical'  # 嚴重
    ), nullable=False, default='warning')

    # 警報狀態
    status = db.Column(db.Enum(
        'active',   # 活躍
        'acknowledged',  # 已確認
        'resolved', # 已解決
        'dismissed' # 已忽略
    ), nullable=False, default='active')

    # 相關實體
    rule_id = db.Column(db.Integer, db.ForeignKey('alert_rules.id'), nullable=True)
    exception_id = db.Column(db.Integer, db.ForeignKey('exception_logs.id'), nullable=True)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)

    # 警報渠道
    sent_channels = db.Column(db.JSON, nullable=True)  # 已發送的渠道
    delivery_status = db.Column(db.JSON, nullable=True)  # 發送狀態

    # 額外信息
    alert_data = db.Column(db.JSON, nullable=True)
    tags = db.Column(db.JSON, nullable=True)

    # 時間戳
    triggered_at = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    acknowledged_at = db.Column(db.DateTime, nullable=True)
    resolved_at = db.Column(db.DateTime, nullable=True)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 關聯
    rule = db.relationship('AlertRule', foreign_keys=[rule_id])
    exception = db.relationship('ExceptionLog', foreign_keys=[exception_id])
    user = db.relationship('User', foreign_keys=[user_id])

    def __repr__(self):
        return f'<Alert {self.title}: {self.severity}>'

    def to_dict(self):
        """轉換為字典格式"""
        return {
            'id': self.id,
            'alert_uuid': self.alert_uuid,
            'alert_type': self.alert_type,
            'title': self.title,
            'message': self.message,
            'severity': self.severity,
            'status': self.status,
            'rule_id': self.rule_id,
            'exception_id': self.exception_id,
            'user_id': self.user_id,
            'sent_channels': self.sent_channels,
            'delivery_status': self.delivery_status,
            'metadata': self.alert_data,
            'tags': self.tags,
            'triggered_at': self.triggered_at.isoformat() if self.triggered_at else None,
            'acknowledged_at': self.acknowledged_at.isoformat() if self.acknowledged_at else None,
            'resolved_at': self.resolved_at.isoformat() if self.resolved_at else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }

    def acknowledge(self, user_id=None):
        """確認警報"""
        self.status = 'acknowledged'
        self.acknowledged_at = datetime.utcnow()
        if user_id:
            self.user_id = user_id

    def resolve(self, user_id=None):
        """解決警報"""
        self.status = 'resolved'
        self.resolved_at = datetime.utcnow()
        if user_id:
            self.user_id = user_id

    def dismiss(self, user_id=None):
        """忽略警報"""
        self.status = 'dismissed'
        self.resolved_at = datetime.utcnow()
        if user_id:
            self.user_id = user_id 