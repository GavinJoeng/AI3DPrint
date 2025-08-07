from .base import db
from datetime import datetime
import uuid


class Metric(db.Model):
    """指標模型"""
    __tablename__ = 'metrics'

    id = db.Column(db.Integer, primary_key=True)
    metric_uuid = db.Column(db.String(36), unique=True, default=lambda: str(uuid.uuid4()))

    # 指標基本信息
    metric_type = db.Column(db.Enum(
        'api_request',      # API請求
        'task_processing',  # 任務處理
        'user_activity',    # 用戶活動
        'system_performance', # 系統性能
        'error_rate',       # 錯誤率
        'response_time',    # 響應時間
        'throughput',       # 吞吐量
        'resource_usage'    # 資源使用
    ), nullable=False)

    metric_name = db.Column(db.String(255), nullable=False)
    metric_value = db.Column(db.Float, nullable=False)
    metric_unit = db.Column(db.String(50), nullable=True)  # 單位：ms, %, count等

    # 相關實體
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=True)
    order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=True)
    printer_id = db.Column(db.String(64), nullable=True)

    # 額外數據
    metric_data = db.Column(db.JSON, nullable=True)  # 存儲額外的指標數據
    tags = db.Column(db.JSON, nullable=True)      # 標籤，用於分類和查詢

    # 時間戳
    timestamp = db.Column(db.DateTime, default=datetime.utcnow, nullable=False)
    created_at = db.Column(db.DateTime, default=datetime.utcnow)

    # 關聯
    user = db.relationship('User', foreign_keys=[user_id])
    task = db.relationship('Task', foreign_keys=[task_id])
    order = db.relationship('Order', foreign_keys=[order_id])

    def __repr__(self):
        return f'<Metric {self.metric_name}: {self.metric_value}>'

    def to_dict(self):
        """轉換為字典格式"""
        return {
            'id': self.id,
            'metric_uuid': self.metric_uuid,
            'metric_type': self.metric_type,
            'metric_name': self.metric_name,
            'metric_value': self.metric_value,
            'metric_unit': self.metric_unit,
            'user_id': self.user_id,
            'task_id': self.task_id,
            'order_id': self.order_id,
            'printer_id': self.printer_id,
            'metadata': self.metric_data,
            'tags': self.tags,
            'timestamp': self.timestamp.isoformat() if self.timestamp else None,
            'created_at': self.created_at.isoformat() if self.created_at else None
        }


class MetricAggregation(db.Model):
    """指標聚合模型"""
    __tablename__ = 'metric_aggregations'

    id = db.Column(db.Integer, primary_key=True)
    aggregation_uuid = db.Column(db.String(36), unique=True, default=lambda: str(uuid.uuid4()))

    # 聚合信息
    metric_type = db.Column(db.String(255), nullable=False)
    metric_name = db.Column(db.String(255), nullable=False)
    aggregation_type = db.Column(db.Enum(
        'min',      # 最小值
        'max',      # 最大值
        'avg',      # 平均值
        'sum',      # 總和
        'count',    # 計數
        'p95',      # 95分位數
        'p99'       # 99分位數
    ), nullable=False)

    # 聚合值
    aggregated_value = db.Column(db.Float, nullable=False)
    count = db.Column(db.Integer, default=0)

    # 時間範圍
    time_bucket = db.Column(db.String(50), nullable=False)  # 1m, 5m, 1h, 1d
    start_time = db.Column(db.DateTime, nullable=False)
    end_time = db.Column(db.DateTime, nullable=False)

    # 標籤
    tags = db.Column(db.JSON, nullable=True)

    # 時間戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)

    def __repr__(self):
        return f'<MetricAggregation {self.metric_name}: {self.aggregated_value}>'

    def to_dict(self):
        """轉換為字典格式"""
        return {
            'id': self.id,
            'aggregation_uuid': self.aggregation_uuid,
            'metric_type': self.metric_type,
            'metric_name': self.metric_name,
            'aggregation_type': self.aggregation_type,
            'aggregated_value': self.aggregated_value,
            'count': self.count,
            'time_bucket': self.time_bucket,
            'start_time': self.start_time.isoformat() if self.start_time else None,
            'end_time': self.end_time.isoformat() if self.end_time else None,
            'tags': self.tags,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        } 