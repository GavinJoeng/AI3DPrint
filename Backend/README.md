# AI3DPrint 后端服务

## 📋 项目简介

AI3DPrint后端服务是一个基于Flask的RESTful API服务，提供3D模型生成、任务管理、用户认证等功能。

## 🚀 快速开始

### 方法1: 使用pip安装（推荐）

```bash
# 1. 克隆项目
git clone <repository-url>
cd AI3DPrint/Backend

# 2. 创建虚拟环境（可选）
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate  # Windows

# 3. 安装依赖
pip install -r requirements.txt

# 4. 启动服务
python app.py
```

### 方法2: 使用conda安装

```bash
# 1. 创建conda环境
conda env create -f environment.yml

# 2. 激活环境
conda activate ai3dprint-backend

# 3. 启动服务
python app.py
```

### 方法3: 使用安装脚本

```bash
# 1. 运行安装脚本
./install_dependencies.sh

# 2. 启动服务
python app.py
```

## 📦 依赖说明

### 核心依赖
- **Flask**: Web框架
- **Flask-CORS**: 跨域资源共享
- **Flask-SQLAlchemy**: 数据库ORM
- **PyMySQL**: MySQL数据库驱动
- **PyJWT**: JWT认证
- **requests**: HTTP请求库

### 3D模型处理
- **trimesh**: 3D模型处理库
- **numpy**: 数值计算库

### 系统监控
- **psutil**: 系统资源监控

### 测试工具
- **pytest**: 测试框架
- **pytest-cov**: 测试覆盖率
- **pytest-mock**: 测试模拟

## 🔧 配置

### 数据库配置
在 `config/config.py` 中配置数据库连接：

```python
SQLALCHEMY_DATABASE_URI = 'mysql+pymysql://username:password@localhost:3306/database_name'
```

### 文件上传配置
```python
UPLOAD_FOLDER = './static/uploads/'
MAX_CONTENT_LENGTH = 5 * 1024 * 1024  # 5MB
```

## 🏃‍♂️ 运行

### 开发模式
```bash
python app.py
```

### 生产模式
```bash
export FLASK_ENV=production
python app.py
```

服务将在 `http://localhost:5001` 启动

## 📁 项目结构

```
Backend/
├── app.py                 # 主应用文件
├── requirements.txt       # Python依赖
├── environment.yml        # Conda环境配置
├── install_dependencies.sh # 安装脚本
├── config/               # 配置文件
│   └── config.py
├── controllers/          # 控制器
│   ├── task_controller.py
│   ├── user_controller.py
│   └── ...
├── models/              # 数据模型
│   ├── base.py
│   ├── task_model.py
│   └── user_model.py
├── services/            # 业务逻辑
│   ├── task_service.py
│   ├── file_service.py
│   └── ...
├── static/              # 静态文件
│   └── uploads/         # 上传文件
├── utils/               # 工具函数
│   ├── logger.py
│   ├── auth_helper.py
│   └── ...
└── tests/               # 测试文件
    ├── unit/
    └── integration/
```

## 🔌 API接口

### 任务管理
- `POST /api/upload` - 上传文件
- `GET /api/tasks` - 获取任务列表
- `GET /api/{task_id}` - 获取任务详情
- `GET /api/{task_id}/obj` - 下载OBJ文件
- `GET /api/{task_id}/stl` - 下载STL文件

### 用户管理
- `POST /api/user/register` - 用户注册
- `POST /api/user/login` - 用户登录
- `GET /api/user/profile` - 获取用户资料

## 🧪 测试

### 运行所有测试
```bash
pytest
```

### 运行特定测试
```bash
pytest tests/unit/test_task_service.py
```

### 生成测试覆盖率报告
```bash
pytest --cov=.
```

## 🔍 调试

### 查看日志
```bash
tail -f logs/task.log
```

### 数据库查询
```bash
python -c "
from app import app
from models.base import db
from models.task_model import Task

with app.app_context():
    tasks = Task.query.all()
    for task in tasks:
        print(f'Task {task.id}: {task.status}')
"
```

## 🛠️ 开发工具

### 创建测试任务
```bash
python create_test_task.py
```

### 更新用户任务
```bash
python update_gavinjoeng_task.py
```

## 📝 注意事项

1. **数据库**: 确保MySQL服务正在运行
2. **文件权限**: 确保uploads目录有写入权限
3. **端口**: 默认使用5001端口，确保端口未被占用
4. **CORS**: 开发环境已配置CORS，生产环境需要相应配置

## 🤝 贡献

1. Fork项目
2. 创建功能分支
3. 提交更改
4. 推送到分支
5. 创建Pull Request

## �� 许可证

本项目采用MIT许可证 