# 測試文檔

## 概述

本項目包含完整的測試套件，包括單元測試、集成測試和端到端測試。

## 測試結構

```
tests/
├── __init__.py
├── conftest.py              # pytest配置和fixtures
├── unit/                    # 單元測試
│   ├── __init__.py
│   ├── test_user_service.py
│   ├── test_task_service.py
│   ├── test_order_service.py
│   ├── test_printer_service.py
│   ├── test_notification_service.py
│   ├── test_admin_service.py
│   ├── test_metric_service.py
│   └── test_exception_service.py
├── integration/             # 集成測試
│   ├── __init__.py
│   ├── test_user_api.py
│   ├── test_task_api.py
│   ├── test_order_api.py
│   ├── test_printer_api.py
│   ├── test_notification_api.py
│   ├── test_admin_api.py
│   ├── test_metric_api.py
│   └── test_exception_api.py
└── fixtures/               # 測試數據
    ├── test_files/
    └── test_data.json
```

## 運行測試

### 基本命令

```bash
# 運行所有測試
python run_tests.py

# 運行單元測試
python run_tests.py --type unit

# 運行集成測試
python run_tests.py --type integration

# 詳細輸出
python run_tests.py --verbose

# 生成覆蓋率報告
python run_tests.py --coverage

# 並行運行測試
python run_tests.py --parallel

# 運行特定測試文件
python run_tests.py --file tests/unit/test_user_service.py

# 運行所有檢查（代碼檢查、安全檢查、測試）
python run_tests.py --all-checks
```

### 使用pytest直接運行

```bash
# 運行所有測試
pytest

# 運行特定目錄
pytest tests/unit/

# 運行特定測試
pytest tests/unit/test_user_service.py::TestUserService::test_register_user_success

# 運行標記的測試
pytest -m unit
pytest -m integration
pytest -m slow

# 生成覆蓋率報告
pytest --cov=app --cov=services --cov=controllers --cov=models --cov-report=html
```

## 測試類型

### 單元測試 (Unit Tests)

- **位置**: `tests/unit/`
- **目的**: 測試單個函數或類的方法
- **特點**: 
  - 快速執行
  - 不依賴外部服務
  - 使用mock對象
  - 測試邊界條件

### 集成測試 (Integration Tests)

- **位置**: `tests/integration/`
- **目的**: 測試多個組件之間的交互
- **特點**:
  - 測試API端點
  - 測試數據庫操作
  - 測試認證和授權
  - 測試錯誤處理

### 端到端測試 (E2E Tests)

- **位置**: `tests/e2e/` (計劃中)
- **目的**: 測試完整的用戶流程
- **特點**:
  - 模擬真實用戶操作
  - 測試完整的工作流程
  - 驗證系統集成

## 測試Fixtures

### 數據庫Fixtures

- `db_session`: 提供測試數據庫會話
- `test_user`: 創建測試用戶
- `test_admin`: 創建測試管理員
- `test_task`: 創建測試任務
- `test_order`: 創建測試訂單
- `test_printer`: 創建測試打印機
- `test_notification`: 創建測試通知

### 認證Fixtures

- `auth_headers`: 提供用戶認證頭
- `admin_headers`: 提供管理員認證頭

### Mock Fixtures

- `mock_ai_processing`: 模擬AI處理
- `mock_file_conversion`: 模擬文件轉換
- `mock_notification_send`: 模擬通知發送
- `mock_metric_recording`: 模擬指標記錄
- `mock_exception_logging`: 模擬異常記錄

## 測試標記

```python
import pytest

@pytest.mark.unit
def test_unit_function():
    pass

@pytest.mark.integration
def test_integration_function():
    pass

@pytest.mark.slow
def test_slow_function():
    pass

@pytest.mark.api
def test_api_endpoint():
    pass

@pytest.mark.database
def test_database_operation():
    pass

@pytest.mark.security
def test_security_feature():
    pass

@pytest.mark.performance
def test_performance():
    pass
```

## 測試最佳實踐

### 1. 測試命名

```python
def test_function_name_should_do_something():
    """測試函數應該做什麼"""
    pass

def test_function_name_with_invalid_input_should_raise_error():
    """測試函數在無效輸入時應該拋出錯誤"""
    pass
```

### 2. 測試結構 (AAA模式)

```python
def test_example():
    # Arrange (準備)
    user_data = {'username': 'test', 'password': 'pass'}
    
    # Act (執行)
    result = UserService.register_user(**user_data)
    
    # Assert (斷言)
    assert result is not None
    assert result.username == 'test'
```

### 3. 測試隔離

```python
def test_isolated_test(db_session):
    """每個測試都應該獨立運行"""
    # 測試代碼
    pass
```

### 4. 錯誤測試

```python
def test_invalid_input():
    """測試無效輸入"""
    with pytest.raises(ValueError, match='錯誤消息'):
        function_with_invalid_input()
```

## 覆蓋率報告

運行覆蓋率測試後，會生成以下報告：

- **終端報告**: 顯示覆蓋率摘要
- **HTML報告**: 詳細的覆蓋率報告，位於 `htmlcov/` 目錄

### 覆蓋率目標

- **總體覆蓋率**: > 80%
- **核心業務邏輯**: > 90%
- **API端點**: > 85%
- **數據庫操作**: > 90%

## 持續集成

### GitHub Actions

```yaml
name: Tests
on: [push, pull_request]
jobs:
  test:
    runs-on: ubuntu-latest
    steps:
      - uses: actions/checkout@v2
      - name: Set up Python
        uses: actions/setup-python@v2
        with:
          python-version: 3.10
      - name: Install dependencies
        run: pip install -r requirements.txt
      - name: Run tests
        run: python run_tests.py --all-checks
```

## 故障排除

### 常見問題

1. **數據庫連接錯誤**
   - 確保測試數據庫配置正確
   - 檢查數據庫服務是否運行

2. **導入錯誤**
   - 確保在虛擬環境中運行
   - 檢查Python路徑設置

3. **測試超時**
   - 檢查網絡連接
   - 調整測試超時設置

### 調試測試

```bash
# 詳細輸出
pytest -v -s

# 只運行失敗的測試
pytest --lf

# 在失敗時停止
pytest -x

# 顯示最慢的測試
pytest --durations=10
```

## 貢獻指南

1. **編寫測試**: 為新功能編寫測試
2. **維護測試**: 更新現有測試以適應代碼變更
3. **測試覆蓋率**: 確保新代碼有足夠的測試覆蓋率
4. **測試文檔**: 更新測試文檔

## 相關文檔

- [pytest官方文檔](https://docs.pytest.org/)
- [Flask測試文檔](https://flask.palletsprojects.com/en/2.3.x/testing/)
- [SQLAlchemy測試文檔](https://docs.sqlalchemy.org/en/14/orm/session_transaction.html#joining-a-session-into-an-external-transaction-such-as-for-test-suites) 