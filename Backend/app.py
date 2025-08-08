from flask import Flask, send_from_directory, redirect
from flask_cors import CORS
from controllers.task_controller import task_bp
from controllers.user_controller import user_bp
from controllers.order_controller import order_bp
from controllers.printer_controller import printer_bp
from controllers.notification_controller import notification_bp
from controllers.admin_controller import admin_bp
from controllers.metric_controller import metric_bp
from controllers.exception_controller import exception_bp
from controllers.api_docs_controller import api_docs_bp
from controllers.innovation_controller import innovation_bp
from config.config import Config
from models.base import init_db
import os

# 检测环境
IS_DEVELOPMENT = os.environ.get('FLASK_ENV') == 'development' or os.environ.get('FLASK_DEBUG') == '1'

if IS_DEVELOPMENT:
    # 开发环境：使用重定向到前端开发服务器
    app = Flask(__name__)
    
    # 配置CORS
    CORS(app, origins=['http://localhost:5173', 'http://127.0.0.1:5173'], supports_credentials=True)
    
    # 添加静态文件服务
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory('./static/uploads', filename)
    
    @app.route('/')
    def index():
        return redirect('http://localhost:5173/')
        
else:
    # 生产环境：直接提供静态文件
    app = Flask(__name__, static_folder='../Frontend/dist', static_url_path='')
    
    # 配置CORS
    CORS(app, supports_credentials=True)
    
    # 添加静态文件服务
    @app.route('/uploads/<path:filename>')
    def uploaded_file(filename):
        return send_from_directory('./static/uploads', filename)
    
    @app.route('/')
    def index():
        return send_from_directory(app.static_folder, 'index.html')
    
    # 处理前端路由（SPA路由）
    @app.route('/<path:path>')
    def serve_frontend(path):
        if os.path.exists(os.path.join(app.static_folder, path)):
            return send_from_directory(app.static_folder, path)
        else:
            # 对于前端路由，返回index.html
            return send_from_directory(app.static_folder, 'index.html')

app.config.from_object(Config)

# 註冊 Blueprint
app.register_blueprint(task_bp, url_prefix='/api')
app.register_blueprint(user_bp, url_prefix='/api/user')
app.register_blueprint(order_bp, url_prefix='/api/order')
app.register_blueprint(printer_bp, url_prefix='/api/printer')
app.register_blueprint(notification_bp, url_prefix='/api/notification')
app.register_blueprint(admin_bp, url_prefix='/api/admin')
app.register_blueprint(metric_bp, url_prefix='/api/metrics')
app.register_blueprint(exception_bp, url_prefix='/api/exception')
app.register_blueprint(api_docs_bp, url_prefix='/api/api-docs')
app.register_blueprint(innovation_bp, url_prefix='/api/innovation')

# 初始化資料庫
init_db(app)

# 初始化API文檔生成器
from docs.api_documentation import api_docs
api_docs.init_app(app)

# 啟動指標監控
if __name__ == '__main__':
    from services.metric_service import MetricService
    from services.exception_service import ExceptionService
    MetricService.start_performance_monitoring()
    MetricService.start_aggregation_scheduler()
    ExceptionService.start_exception_monitoring()
    app.run(debug=True, port=5001, host='0.0.0.0')
