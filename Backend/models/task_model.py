from .base import db
from datetime import datetime
import uuid


class Task(db.Model):
    __tablename__ = 'tasks'

    id = db.Column(db.Integer, primary_key=True)
    task_uuid = db.Column(db.String(36), unique=True, default=lambda: str(uuid.uuid4()))

    # 文件路徑
    photo_path = db.Column(db.String(255), nullable=False)  # 原始圖片路徑
    obj_path = db.Column(db.String(255), nullable=True)     # AI生成的OBJ文件路徑
    stl_path = db.Column(db.String(255), nullable=True)     # 轉換後的STL文件路徑
    gcode_path = db.Column(db.String(255), nullable=True)   # 切片後的G-code文件路徑

    # 詳細狀態追蹤
    status = db.Column(db.Enum(
        'uploaded',        # 文件已上傳
        'ai_processing',   # AI模型生成中
        'ai_completed',    # AI模型生成完成
        'converting',      # 文件格式轉換中
        'ready_to_print',  # 準備打印
        'queued',          # 排隊等待打印
        'printing',        # 正在打印
        'paused',          # 打印暫停
        'completed',       # 打印完成
        'failed',          # 任務失敗
        'cancelled'        # 任務取消
    ), default='uploaded', nullable=False)

    # 進度追蹤
    ai_progress = db.Column(db.Integer, default=0)      # AI生成進度 (0-100)
    conversion_progress = db.Column(db.Integer, default=0)  # 轉換進度 (0-100)
    print_progress = db.Column(db.Integer, default=0)   # 打印進度 (0-100)

    # 打印機信息
    printer_id = db.Column(db.String(64), nullable=True)    # 打印機ID
    printer_name = db.Column(db.String(128), nullable=True) # 打印機名稱
    print_job_id = db.Column(db.String(64), nullable=True)  # 打印任務ID

    # 打印參數
    print_settings = db.Column(db.Text, nullable=True)      # JSON格式的打印設置
    estimated_time = db.Column(db.Integer, nullable=True)   # 預估打印時間（分鐘）
    material_used = db.Column(db.String(64), nullable=True) # 使用的材料

    # 任務控制
    retry_count = db.Column(db.Integer, default=0)
    max_retries = db.Column(db.Integer, default=3)
    priority = db.Column(db.Integer, default=5)  # 1-10，數字越小優先級越高

    # 外鍵
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=True)
    # order_id = db.Column(db.Integer, db.ForeignKey('orders.id'), nullable=True)  # 暫時移除

    # 錯誤和日誌
    error_message = db.Column(db.Text, nullable=True)
    error_code = db.Column(db.String(64), nullable=True)
    last_error_at = db.Column(db.DateTime, nullable=True)

    # 時間戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    ai_started_at = db.Column(db.DateTime, nullable=True)
    ai_completed_at = db.Column(db.DateTime, nullable=True)
    conversion_started_at = db.Column(db.DateTime, nullable=True)
    conversion_completed_at = db.Column(db.DateTime, nullable=True)
    print_started_at = db.Column(db.DateTime, nullable=True)
    print_completed_at = db.Column(db.DateTime, nullable=True)

    # 關聯
    user = db.relationship('User', back_populates='tasks', foreign_keys=[user_id])
    # order = db.relationship('Order', foreign_keys=[order_id])  # 暫時移除

    def __repr__(self):
        return f'<Task {self.task_uuid}>'

    def to_dict(self):
        """轉換為字典格式"""
        return {
            'id': self.id,
            'task_uuid': self.task_uuid,
            'photo_path': self.photo_path,
            'photo_url': self.get_photo_url(),  # 添加可访问的URL
            'obj_path': self.obj_path,
            'obj_url': self.get_obj_url(),  # 添加OBJ文件URL
            'stl_path': self.stl_path,
            'stl_url': self.get_stl_url(),  # 添加STL文件URL
            'gcode_path': self.gcode_path,
            'status': self.status,
            'ai_progress': self.ai_progress,
            'conversion_progress': self.conversion_progress,
            'print_progress': self.print_progress,
            'printer_id': self.printer_id,
            'printer_name': self.printer_name,
            'print_job_id': self.print_job_id,
            'print_settings': self.print_settings,
            'estimated_time': self.estimated_time,
            'material_used': self.material_used,
            'retry_count': self.retry_count,
            'max_retries': self.max_retries,
            'priority': self.priority,
            'user_id': self.user_id,
            # 'order_id': self.order_id,  # 暫時移除
            'error_message': self.error_message,
            'error_code': self.error_code,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None,
            'ai_started_at': self.ai_started_at.isoformat() if self.ai_started_at else None,
            'ai_completed_at': self.ai_completed_at.isoformat() if self.ai_completed_at else None,
            'conversion_started_at': self.conversion_started_at.isoformat() if self.conversion_started_at else None,
            'conversion_completed_at': self.conversion_completed_at.isoformat() if self.conversion_completed_at else None,
            'print_started_at': self.print_started_at.isoformat() if self.print_started_at else None,
            'print_completed_at': self.print_completed_at.isoformat() if self.print_completed_at else None
        }

    def get_photo_url(self):
        """生成可访问的图片URL"""
        if not self.photo_path:
            return None
        
        # 从文件路径中提取相对路径
        # photo_path 格式: ./static/uploads/user_id/filename
        # 需要转换为: /uploads/user_id/filename
        relative_path = self.photo_path.replace('./static', '')
        return f"http://localhost:5001{relative_path}"
    
    def get_obj_url(self):
        """生成可访问的OBJ文件URL"""
        if not self.obj_path:
            return None
        
        # 从文件路径中提取相对路径
        relative_path = self.obj_path.replace('./static', '')
        return f"http://localhost:5001{relative_path}"
    
    def get_stl_url(self):
        """生成可访问的STL文件URL"""
        if not self.stl_path:
            return None
        
        # 从文件路径中提取相对路径
        relative_path = self.stl_path.replace('./static', '')
        return f"http://localhost:5001{relative_path}"
    
    def get_result_url(self):
        """生成可访问的结果文件URL"""
        if not self.stl_path:
            return None
        
        # 从文件路径中提取相对路径
        relative_path = self.stl_path.replace('./static', '')
        return f"http://localhost:5001{relative_path}"