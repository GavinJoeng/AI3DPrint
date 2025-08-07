from .base import db
from datetime import datetime
import json


class Printer(db.Model):
    __tablename__ = 'printers'

    id = db.Column(db.Integer, primary_key=True)
    printer_id = db.Column(db.String(64), unique=True, nullable=False)
    name = db.Column(db.String(128), nullable=False)
    model = db.Column(db.String(128), nullable=True)
    location = db.Column(db.String(255), nullable=True)
    
    # 打印機狀態
    status = db.Column(db.Enum(
        'online',      # 在線
        'offline',     # 離線
        'printing',    # 正在打印
        'paused',      # 暫停
        'error',       # 錯誤
        'maintenance'  # 維護中
    ), default='offline', nullable=False)
    
    # 打印機信息
    ip_address = db.Column(db.String(45), nullable=True)  # IPv4/IPv6
    port = db.Column(db.Integer, nullable=True)
    api_key = db.Column(db.String(255), nullable=True)
    
    # 打印機能力
    max_build_volume = db.Column(db.String(64), nullable=True)  # 例如: "200x200x200"
    supported_materials = db.Column(db.Text, nullable=True)      # JSON格式
    supported_formats = db.Column(db.Text, nullable=True)        # JSON格式
    
    # 當前任務
    current_task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=True)
    current_job_id = db.Column(db.String(64), nullable=True)
    
    # 打印機狀態信息
    temperature = db.Column(db.Float, nullable=True)      # 當前溫度
    target_temperature = db.Column(db.Float, nullable=True)  # 目標溫度
    print_progress = db.Column(db.Integer, default=0)     # 當前打印進度 (0-100)
    estimated_time_left = db.Column(db.Integer, nullable=True)  # 剩餘時間（分鐘）
    
    # 錯誤信息
    error_message = db.Column(db.Text, nullable=True)
    error_code = db.Column(db.String(64), nullable=True)
    
    # 統計信息
    total_prints = db.Column(db.Integer, default=0)
    successful_prints = db.Column(db.Integer, default=0)
    failed_prints = db.Column(db.Integer, default=0)
    total_print_time = db.Column(db.Integer, default=0)  # 總打印時間（分鐘）
    
    # 時間戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    last_seen = db.Column(db.DateTime, nullable=True)
    
    # 關聯
    current_task = db.relationship('Task', foreign_keys=[current_task_id])
    
    def __repr__(self):
        return f'<Printer {self.printer_id}>'
    
    def to_dict(self):
        """轉換為字典格式"""
        return {
            'id': self.id,
            'printer_id': self.printer_id,
            'name': self.name,
            'model': self.model,
            'location': self.location,
            'status': self.status,
            'ip_address': self.ip_address,
            'port': self.port,
            'max_build_volume': self.max_build_volume,
            'supported_materials': json.loads(self.supported_materials) if self.supported_materials else [],
            'supported_formats': json.loads(self.supported_formats) if self.supported_formats else [],
            'current_task_id': self.current_task_id,
            'current_job_id': self.current_job_id,
            'temperature': self.temperature,
            'target_temperature': self.target_temperature,
            'print_progress': self.print_progress,
            'estimated_time_left': self.estimated_time_left,
            'error_message': self.error_message,
            'error_code': self.error_code,
            'total_prints': self.total_prints,
            'successful_prints': self.successful_prints,
            'failed_prints': self.failed_prints,
            'total_print_time': self.total_print_time,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'last_seen': self.last_seen.isoformat() if self.last_seen else None
        }
    
    def is_available(self):
        """檢查打印機是否可用"""
        return self.status in ['online', 'paused'] and not self.current_task_id
    
    def can_print(self, material=None, format_type=None):
        """檢查打印機是否支持指定的材料和格式"""
        if material and self.supported_materials:
            materials = json.loads(self.supported_materials)
            if material not in materials:
                return False
        
        if format_type and self.supported_formats:
            formats = json.loads(self.supported_formats)
            if format_type not in formats:
                return False
        
        return True 