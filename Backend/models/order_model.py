from models.base import db
from datetime import datetime
import uuid

class Order(db.Model):
    __tablename__ = 'orders'
    
    id = db.Column(db.Integer, primary_key=True)
    order_number = db.Column(db.String(50), unique=True, nullable=False)
    user_id = db.Column(db.Integer, db.ForeignKey('users.id'), nullable=False)
    task_id = db.Column(db.Integer, db.ForeignKey('tasks.id'), nullable=True)
    
    # 訂單信息
    amount = db.Column(db.Numeric(10, 2), nullable=False)  # 訂單金額
    currency = db.Column(db.String(3), default='CNY')  # 貨幣類型
    description = db.Column(db.String(255))  # 訂單描述
    
    # 支付相關
    payment_method = db.Column(db.String(20))  # 支付方式：wechat, alipay, etc.
    payment_status = db.Column(db.String(20), default='pending')  # pending, paid, failed, refunded
    payment_id = db.Column(db.String(100))  # 第三方支付ID
    paid_at = db.Column(db.DateTime)  # 支付時間
    
    # 訂單狀態
    status = db.Column(db.String(20), default='created')  # created, paid, processing, completed, cancelled
    shipping_address = db.Column(db.Text)  # 收貨地址
    contact_phone = db.Column(db.String(20))  # 聯繫電話
    
    # 時間戳
    created_at = db.Column(db.DateTime, default=datetime.utcnow)
    updated_at = db.Column(db.DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    # 關聯
    user = db.relationship('User', back_populates='orders', foreign_keys=[user_id])
    task = db.relationship('Task', foreign_keys=[task_id])
    
    def __init__(self, **kwargs):
        super(Order, self).__init__(**kwargs)
        if not self.order_number:
            self.order_number = self.generate_order_number()
    
    def generate_order_number(self):
        """生成訂單號"""
        timestamp = datetime.utcnow().strftime('%Y%m%d%H%M%S')
        random_suffix = uuid.uuid4().hex[:6].upper()
        return f"ORD{timestamp}{random_suffix}"
    
    def to_dict(self):
        """轉換為字典格式"""
        return {
            'id': self.id,
            'order_number': self.order_number,
            'user_id': self.user_id,
            'task_id': self.task_id,
            'amount': float(self.amount) if self.amount else 0,
            'currency': self.currency,
            'description': self.description,
            'payment_method': self.payment_method,
            'payment_status': self.payment_status,
            'payment_id': self.payment_id,
            'paid_at': self.paid_at.isoformat() if self.paid_at else None,
            'status': self.status,
            'shipping_address': self.shipping_address,
            'contact_phone': self.contact_phone,
            'created_at': self.created_at.isoformat() if self.created_at else None,
            'updated_at': self.updated_at.isoformat() if self.updated_at else None
        }
    
    def __repr__(self):
        return f'<Order {self.order_number}>'
