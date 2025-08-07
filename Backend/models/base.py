from flask_sqlalchemy import SQLAlchemy

db = SQLAlchemy()

def init_db(app):
    db.init_app(app)
    with app.app_context():
        from .task_model import Task
        from .user_model import User
        from .order_model import Order
        from .printer_model import Printer
        from .notification_model import Notification
        from .metric_model import Metric, MetricAggregation
        from .exception_model import ExceptionLog, AlertRule, Alert
        db.create_all()