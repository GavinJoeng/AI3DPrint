# AI3D打印服务

一个基于AI技术的3D打印服务平台，支持从图片自动生成3D模型并提供专业的3D打印服务。

## 🚀 功能特性

### 前端功能
- **用户认证系统** - 支持注册、登录、游客登录
- **文件上传** - 支持图片上传，AI自动生成3D模型
- **任务管理** - 实时查看任务状态和进度
- **订单管理** - 完整的订单流程管理
- **个人中心** - 用户资料管理和统计信息
- **管理后台** - 系统管理和数据监控
- **响应式设计** - 支持桌面端和移动端

### 后端功能
- **RESTful API** - 完整的API接口设计
- **用户管理** - 用户注册、登录、权限控制
- **任务处理** - AI模型生成和任务状态管理
- **文件管理** - 安全的文件上传和存储
- **订单系统** - 订单创建、支付、状态管理
- **通知系统** - 实时通知和消息推送
- **监控系统** - 性能监控和错误追踪

## 🛠️ 技术栈

### 前端
- **Vue 3** - 渐进式JavaScript框架
- **Vuetify 3** - Material Design组件库
- **Vue Router** - 官方路由管理器
- **Pinia** - 状态管理库
- **Axios** - HTTP客户端
- **TypeScript** - 类型安全的JavaScript

### 后端
- **Flask** - Python Web框架
- **SQLAlchemy** - ORM数据库工具
- **JWT** - 身份认证
- **Redis** - 缓存和会话存储
- **Celery** - 异步任务队列
- **OpenAI API** - AI模型生成

## 📦 项目结构

```
AI3DPrint/
├── Backend/                 # 后端代码
│   ├── app.py              # 主应用文件
│   ├── controllers/        # 控制器层
│   ├── services/          # 业务逻辑层
│   ├── models/            # 数据模型
│   ├── utils/             # 工具函数
│   └── tests/             # 测试文件
├── Frontend/              # 前端代码
│   ├── src/
│   │   ├── components/    # 组件
│   │   ├── views/         # 页面
│   │   ├── stores/        # 状态管理
│   │   ├── services/      # API服务
│   │   └── router/        # 路由配置
│   └── package.json
└── README.md
```

## 🚀 快速开始

### 环境要求
- Node.js 18+
- Python 3.8+
- Redis
- MySQL/PostgreSQL

### 后端启动

1. 进入后端目录
```bash
cd Backend
```

2. 创建虚拟环境
```bash
python -m venv venv
source venv/bin/activate  # Linux/Mac
# 或
venv\Scripts\activate     # Windows
```

3. 安装依赖
```bash
pip install -r requirements.txt
```

4. 配置环境变量
```bash
cp .env.example .env
# 编辑 .env 文件，配置数据库连接等信息
```

5. 初始化数据库
```bash
python reset_db.py
```

6. 启动后端服务
```bash
python app.py
```

后端服务将在 `http://localhost:5001` 启动

### 前端启动

1. 进入前端目录
```bash
cd Frontend
```

2. 安装依赖
```bash
npm install
```

3. 启动开发服务器
```bash
npm run dev
```

前端应用将在 `http://localhost:5173` 启动

## 📱 使用说明

### 用户流程
1. **注册/登录** - 创建账户或使用游客模式
2. **上传图片** - 上传想要打印的物体图片
3. **AI处理** - 系统自动生成3D模型
4. **确认订单** - 查看模型并创建打印订单
5. **支付** - 完成支付流程
6. **等待打印** - 系统处理并配送

### 管理员功能
- 用户管理
- 任务监控
- 订单管理
- 系统设置
- 数据统计

## 🔧 API文档

API文档可通过以下方式访问：
- Swagger UI: `http://localhost:5001/api/api-docs/html`
- JSON格式: `http://localhost:5001/api/api-docs/swagger`

### 主要API端点

#### 用户相关
- `POST /api/user/register` - 用户注册
- `POST /api/user/login` - 用户登录
- `POST /api/user/guest` - 游客登录
- `GET /api/user/profile` - 获取用户资料
- `PUT /api/user/profile` - 更新用户资料

#### 任务相关
- `POST /api/upload` - 上传文件
- `GET /api/status/{task_id}` - 获取任务状态
- `GET /api/result/{task_id}` - 获取任务结果
- `GET /api/tasks` - 获取任务列表
- `POST /api/process/{task_id}` - 处理任务

#### 订单相关
- `POST /api/order` - 创建订单
- `GET /api/order` - 获取订单列表
- `GET /api/order/{order_id}` - 获取订单详情
- `PUT /api/order/{order_id}` - 更新订单

## 🧪 测试

### 后端测试
```bash
cd Backend
python run_tests.py
```

### 前端测试
```bash
cd Frontend
npm run test
```

## 📊 部署

### 生产环境部署
1. 构建前端
```bash
cd Frontend
npm run build
```

2. 配置生产环境
```bash
cd Backend
# 配置生产环境变量
export FLASK_ENV=production
```

3. 使用Gunicorn启动后端
```bash
gunicorn -w 4 -b 0.0.0.0:5001 app:app
```

## 🤝 贡献

欢迎提交Issue和Pull Request！

### 开发规范
- 使用ESLint和Prettier保持代码风格一致
- 提交前运行测试确保功能正常
- 遵循Git提交规范

## 📄 许可证

本项目采用MIT许可证 - 查看 [LICENSE](LICENSE) 文件了解详情

## 📞 联系我们

- 邮箱: contact@ai3dprint.com
- 电话: 400-123-4567
- 地址: 北京市朝阳区科技园区

## 🙏 致谢

感谢所有为这个项目做出贡献的开发者和用户！ 