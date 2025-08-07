import pytest
import os
import tempfile
from flask import Flask
from sqlalchemy import create_engine
from sqlalchemy.orm import sessionmaker

# 添加項目根目錄到Python路徑
import sys
sys.path.insert(0, os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from app import app as flask_app
from models.base import db
from services.user_service import UserService
from services.task_service import TaskService
from services.order_service import OrderService
from services.printer_service import PrinterService
from services.notification_service import NotificationService
from services.admin_service import AdminService
from services.metric_service import MetricService
from services.exception_service import ExceptionService


@pytest.fixture(scope='session')
def app():
    """創建測試應用程序"""
    # 配置測試數據庫
    flask_app.config['TESTING'] = True
    flask_app.config['SQLALCHEMY_DATABASE_URI'] = 'sqlite:///:memory:'
    flask_app.config['SQLALCHEMY_TRACK_MODIFICATIONS'] = False
    flask_app.config['SECRET_KEY'] = 'test-secret-key'
    
    return flask_app


@pytest.fixture(scope='function')
def client(app):
    """創建測試客戶端"""
    with app.test_client() as client:
        with app.app_context():
            # 創建所有表
            db.create_all()
            yield client
            # 清理數據庫
            db.session.remove()
            db.drop_all()


@pytest.fixture(scope='function')
def db_session(app):
    """創建數據庫會話"""
    with app.app_context():
        db.create_all()
        yield db.session
        db.session.remove()
        db.drop_all()


@pytest.fixture
def test_user(db_session):
    """創建測試用戶"""
    user_data = {
        'username': 'testuser',
        'password': 'testpass123',
        'email': 'test@example.com',
        'is_admin': False
    }
    
    user = UserService.register_user(**user_data)
    return user


@pytest.fixture
def test_admin(db_session):
    """創建測試管理員"""
    admin_data = {
        'username': 'admin',
        'password': 'admin123',
        'email': 'admin@example.com',
        'is_admin': True
    }
    
    admin = UserService.register_user(**admin_data)
    return admin


@pytest.fixture
def auth_headers(test_user):
    """創建認證頭"""
    token = test_user.generate_token()
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def admin_headers(test_admin):
    """創建管理員認證頭"""
    token = test_admin.generate_token()
    return {'Authorization': f'Bearer {token}'}


@pytest.fixture
def test_task(db_session, test_user):
    """創建測試任務"""
    from models.task_model import Task
    
    task = Task(
        photo_path='/tmp/test_file.obj',
        user_id=test_user.id,
        status='uploaded'
    )
    
    db_session.add(task)
    db_session.commit()
    return task


@pytest.fixture
def test_order(db_session, test_user):
    """創建測試訂單"""
    order_data = {
        'user_id': test_user.id,
        'amount': 100.0,
        'currency': 'CNY',
        'payment_method': 'alipay',
        'status': 'pending'
    }
    
    order = OrderService.create_order(**order_data)
    return order


@pytest.fixture
def test_printer(db_session):
    """創建測試打印機"""
    from models.printer_model import Printer
    
    printer = Printer(
        printer_id='test_printer_001',
        name='Test Printer',
        model='Test Model',
        status='online',
        ip_address='192.168.1.100',
        port=8080
    )
    
    db_session.add(printer)
    db_session.commit()
    return printer


@pytest.fixture
def test_notification(db_session, test_user):
    """創建測試通知"""
    notification_data = {
        'user_id': test_user.id,
        'title': 'Test Notification',
        'message': 'This is a test notification',
        'notification_type': 'system',
        'priority': 'normal'
    }
    
    notification = NotificationService.create_notification(**notification_data)
    return notification


@pytest.fixture
def temp_file():
    """創建臨時文件"""
    with tempfile.NamedTemporaryFile(delete=False, suffix='.obj') as f:
        f.write(b'Test file content')
        temp_path = f.name
    
    yield temp_path
    
    # 清理臨時文件
    if os.path.exists(temp_path):
        os.unlink(temp_path)


@pytest.fixture
def mock_ai_processing(monkeypatch):
    """模擬AI處理"""
    def mock_process(*args, **kwargs):
        return True
    
    monkeypatch.setattr(TaskService, '_start_ai_processing', mock_process)
    return mock_process


@pytest.fixture
def mock_file_conversion(monkeypatch):
    """模擬文件轉換"""
    def mock_convert(*args, **kwargs):
        return '/tmp/converted_file.stl'
    
    monkeypatch.setattr(TaskService, '_start_file_conversion', mock_convert)
    return mock_convert


@pytest.fixture
def mock_notification_send(monkeypatch):
    """模擬通知發送"""
    def mock_send(*args, **kwargs):
        return True
    
    monkeypatch.setattr(NotificationService, '_send_notifications', mock_send)
    return mock_send


@pytest.fixture
def mock_metric_recording(monkeypatch):
    """模擬指標記錄"""
    def mock_record(*args, **kwargs):
        return True
    
    monkeypatch.setattr(MetricService, 'record_metric', mock_record)
    return mock_record


@pytest.fixture
def mock_exception_logging(monkeypatch):
    """模擬異常記錄"""
    def mock_log(*args, **kwargs):
        return True
    
    monkeypatch.setattr(ExceptionService, 'log_exception', mock_log)
    return mock_log


class TestConfig:
    """測試配置類"""
    TESTING = True
    SQLALCHEMY_DATABASE_URI = 'sqlite:///:memory:'
    SQLALCHEMY_TRACK_MODIFICATIONS = False
    SECRET_KEY = 'test-secret-key'
    JWT_SECRET_KEY = 'test-jwt-secret'
    JWT_ACCESS_TOKEN_EXPIRES = 3600
    UPLOAD_FOLDER = '/tmp/test_uploads'
    MAX_CONTENT_LENGTH = 16 * 1024 * 1024  # 16MB 