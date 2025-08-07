# API文檔模塊

## 概述

API文檔模塊是一個自動化的API文檔生成和管理系統，基於Flask-RESTX框架構建。它能夠自動生成Swagger風格的API文檔，支持多種格式輸出，並提供完整的文檔管理功能。

## 功能特性

### 🔧 核心功能
- **自動文檔生成**: 基於Flask-RESTX自動生成Swagger/OpenAPI規範
- **多格式輸出**: 支持JSON、Markdown、HTML三種格式
- **實時更新**: 文檔與API代碼同步更新
- **版本管理**: 支持文檔版本控制和備份

### 📊 文檔格式
- **Swagger JSON**: 標準的OpenAPI 3.0規範
- **Markdown**: 易於閱讀和維護的文檔格式
- **HTML**: 美觀的網頁版文檔，支持在線查看

### 🛠️ 管理功能
- **文檔狀態監控**: 實時查看文檔生成狀態
- **文件下載**: 支持各種格式文檔的下載
- **備份管理**: 自動備份和清理舊版本
- **統計信息**: 詳細的文檔統計和報告

## 目錄結構

```
docs/
├── __init__.py                 # 包初始化文件
├── README.md                   # 本文檔
├── api_documentation.py        # API文檔生成器
├── api/                        # 生成的API文檔
│   ├── __init__.py
│   ├── swagger.json           # Swagger規範文件
│   ├── api_documentation.md   # Markdown文檔
│   └── api_documentation.html # HTML文檔
└── backup/                     # 文檔備份目錄
    └── YYYYMMDD_HHMMSS/       # 時間戳備份
```

## 快速開始

### 1. 安裝依賴

```bash
pip install flask-restx==1.3.0
```

### 2. 初始化API文檔生成器

```python
from docs.api_documentation import api_docs

# 在Flask應用中初始化
api_docs.init_app(app)
```

### 3. 生成API文檔

```python
# 生成所有格式的文檔
success = api_docs.generate_documentation()

# 導出OpenAPI規範
spec = api_docs.export_openapi_spec()
```

### 4. 訪問文檔

- **Swagger UI**: `http://localhost:5001/api/docs`
- **API文檔狀態**: `http://localhost:5001/api/api-docs/status`
- **下載文檔**: `http://localhost:5001/api/api-docs/download/<format>`

## API端點

### 文檔生成
- `POST /api/api-docs/generate` - 生成API文檔（需要管理員權限）

### 文檔查看
- `GET /api/api-docs/swagger` - 獲取Swagger JSON
- `GET /api/api-docs/markdown` - 獲取Markdown文檔
- `GET /api/api-docs/html` - 獲取HTML文檔
- `GET /api/api-docs/openapi` - 獲取OpenAPI規範

### 文檔下載
- `GET /api/api-docs/download/swagger` - 下載Swagger JSON
- `GET /api/api-docs/download/markdown` - 下載Markdown文檔
- `GET /api/api-docs/download/html` - 下載HTML文檔

### 狀態管理
- `GET /api/api-docs/status` - 獲取文檔生成狀態

## 使用示例

### 生成API文檔

```bash
# 使用curl生成文檔
curl -X POST http://localhost:5001/api/api-docs/generate \
  -H "Authorization: Bearer <admin_token>"
```

### 查看文檔狀態

```bash
# 獲取文檔狀態
curl http://localhost:5001/api/api-docs/status
```

### 下載文檔

```bash
# 下載Swagger JSON
curl -O http://localhost:5001/api/api-docs/download/swagger

# 下載Markdown文檔
curl -O http://localhost:5001/api/api-docs/download/markdown

# 下載HTML文檔
curl -O http://localhost:5001/api/api-docs/download/html
```

## 配置選項

### API文檔生成器配置

```python
# 在api_documentation.py中配置
api = Api(
    app,
    version='1.0',
    title='3D打印服務API',
    description='3D打印服務的RESTful API文檔',
    doc='/api/docs',
    authorizations={
        'apikey': {
            'type': 'apiKey',
            'in': 'header',
            'name': 'Authorization',
            'description': 'JWT Token: Bearer <token>'
        }
    },
    security='apikey'
)
```

### 文檔輸出配置

```python
# 自定義文檔輸出目錄
docs_dir = 'docs/api'
os.makedirs(docs_dir, exist_ok=True)

# 自定義備份保留天數
backup_keep_days = 30
```

## 文檔格式說明

### Swagger JSON
- 符合OpenAPI 3.0規範
- 可用於Swagger UI、Postman等工具
- 支持API測試和調試

### Markdown
- 結構化的文檔格式
- 易於版本控制
- 支持GitHub等平台直接顯示

### HTML
- 美觀的網頁界面
- 響應式設計
- 支持在線查看和打印

## 最佳實踐

### 1. 定期生成文檔
```python
# 在應用啟動時自動生成文檔
if __name__ == '__main__':
    api_docs.generate_documentation()
    app.run(debug=True)
```

### 2. 版本控制
```python
# 在API更新後備份舊文檔
from services.api_docs_service import APIDocsService

# 備份當前文檔
APIDocsService.backup_documentation()

# 生成新文檔
api_docs.generate_documentation()
```

### 3. 自動清理
```python
# 定期清理舊備份
APIDocsService.cleanup_old_backups(keep_days=30)
```

## 故障排除

### 常見問題

1. **文檔生成失敗**
   - 檢查Flask-RESTX是否正確安裝
   - 確認API命名空間已正確註冊
   - 查看日誌文件獲取詳細錯誤信息

2. **權限錯誤**
   - 確認用戶具有管理員權限
   - 檢查JWT token是否有效

3. **文件路徑錯誤**
   - 確認docs目錄存在且有寫入權限
   - 檢查文件路徑配置是否正確

### 日誌查看

```python
from utils.logger import logger

# 查看API文檔相關日誌
logger.info("API文檔生成開始")
logger.error("API文檔生成失敗: {error}")
```

## 擴展功能

### 自定義文檔模板
```python
def _generate_custom_docs(self, file_path, swagger_json):
    """生成自定義格式文檔"""
    # 實現自定義文檔生成邏輯
    pass
```

### 集成CI/CD
```yaml
# GitHub Actions示例
- name: Generate API Documentation
  run: |
    python -c "
    from docs.api_documentation import api_docs
    api_docs.generate_documentation()
    "
```

### 自動部署
```bash
# 自動部署到文檔服務器
rsync -av docs/api/ user@server:/var/www/api-docs/
```

## 貢獻指南

1. Fork項目
2. 創建功能分支
3. 提交更改
4. 發起Pull Request

## 許可證

本項目採用MIT許可證。

## 更新日誌

### v1.0.0 (2025-07-27)
- 初始版本發布
- 支持Swagger、Markdown、HTML三種格式
- 完整的文檔管理功能
- 備份和版本控制 