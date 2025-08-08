# 数据库内容总结

## 数据库概览

**数据库文件位置：** `Backend/instance/app.db`  
**数据库类型：** SQLite  
**数据库大小：** 110,592 字节 (约 108 KB)  
**创建时间：** 2025-08-08 13:10

## 数据库表结构

### 1. 用户表 (users)
**记录数：** 3 条

**表结构：**
```sql
CREATE TABLE users (
    id INTEGER NOT NULL, 
    username VARCHAR(80), 
    email VARCHAR(120), 
    phone VARCHAR(20), 
    password_hash VARCHAR(255), 
    wechat_openid VARCHAR(100), 
    alipay_userid VARCHAR(100), 
    is_guest BOOLEAN, 
    is_active BOOLEAN, 
    is_admin BOOLEAN, 
    created_at DATETIME, 
    updated_at DATETIME, 
    PRIMARY KEY (id)
);
```

**当前数据：**
| ID | 用户名 | 邮箱 | 是否游客 | 是否管理员 | 创建时间 |
|----|--------|------|----------|------------|----------|
| 1 | guest_8a6fef57 | - | 是 | 否 | 2025-08-08 11:46:39 |
| 2 | guest_fdd9efea | - | 是 | 否 | 2025-08-08 12:01:58 |
| 3 | guest_9ae240b1 | - | 是 | 否 | 2025-08-08 12:10:00 |

**分析：**
- 所有用户都是游客用户（通过游客登录功能创建）
- 没有正式注册用户
- 没有管理员用户
- 用户创建时间集中在测试期间

### 2. 任务表 (tasks)
**记录数：** 0 条

**表结构：**
```sql
CREATE TABLE tasks (
    id INTEGER NOT NULL, 
    task_uuid VARCHAR(36), 
    photo_path VARCHAR(255) NOT NULL, 
    obj_path VARCHAR(255), 
    stl_path VARCHAR(255), 
    gcode_path VARCHAR(255), 
    status VARCHAR(14) NOT NULL, 
    ai_progress INTEGER, 
    conversion_progress INTEGER, 
    print_progress INTEGER, 
    printer_id VARCHAR(64), 
    printer_name VARCHAR(128), 
    print_job_id VARCHAR(64), 
    print_settings TEXT, 
    estimated_time INTEGER, 
    material_used VARCHAR(64), 
    retry_count INTEGER, 
    max_retries INTEGER, 
    priority INTEGER, 
    user_id INTEGER, 
    error_message TEXT, 
    error_code VARCHAR(64), 
    last_error_at DATETIME, 
    created_at DATETIME, 
    updated_at DATETIME, 
    ai_started_at DATETIME, 
    ai_completed_at DATETIME, 
    conversion_started_at DATETIME, 
    conversion_completed_at DATETIME, 
    print_started_at DATETIME, 
    print_completed_at DATETIME, 
    PRIMARY KEY (id)
);
```

**分析：**
- 目前没有创建任何任务
- 表结构完整，支持完整的任务生命周期管理
- 包含AI处理、转换、打印等各个阶段的进度跟踪

### 3. 订单表 (orders)
**记录数：** 0 条

**表结构：**
```sql
CREATE TABLE orders (
    id INTEGER NOT NULL, 
    order_number VARCHAR(50) NOT NULL, 
    user_id INTEGER NOT NULL, 
    task_id INTEGER, 
    amount NUMERIC(10, 2) NOT NULL, 
    currency VARCHAR(3), 
    description VARCHAR(255), 
    payment_method VARCHAR(20), 
    payment_status VARCHAR(20), 
    payment_id VARCHAR(100), 
    paid_at DATETIME, 
    status VARCHAR(20), 
    shipping_address TEXT, 
    contact_phone VARCHAR(20), 
    created_at DATETIME, 
    updated_at DATETIME, 
    PRIMARY KEY (id)
);
```

**分析：**
- 目前没有创建任何订单
- 表结构支持完整的订单管理功能
- 包含支付、配送等商业功能

### 4. 打印机表 (printers)
**记录数：** 0 条

**分析：**
- 目前没有配置任何打印机
- 支持多打印机管理

### 5. 通知表 (notifications)
**记录数：** 0 条

**分析：**
- 目前没有系统通知
- 支持用户通知管理

### 6. 指标表 (metrics)
**记录数：** 0 条

**分析：**
- 目前没有收集系统指标数据
- 支持性能监控和分析

### 7. 异常日志表 (exception_logs)
**记录数：** 0 条

**分析：**
- 目前没有记录异常日志
- 支持错误追踪和调试

### 8. 指标聚合表 (metric_aggregations)
**记录数：** 0 条

**分析：**
- 目前没有聚合指标数据
- 支持数据分析和报表

### 9. 告警规则表 (alert_rules)
**记录数：** 0 条

**分析：**
- 目前没有配置告警规则
- 支持系统监控和告警

### 10. 告警表 (alerts)
**记录数：** 0 条

**分析：**
- 目前没有触发任何告警
- 支持系统状态监控

## 数据库状态总结

### 当前状态
- **数据库已初始化**：所有表结构都已创建
- **只有测试数据**：仅包含3个游客用户
- **功能未使用**：核心功能（任务、订单等）尚未使用
- **系统干净**：没有错误日志或异常记录

### 数据特点
1. **游客用户为主**：所有用户都是通过游客登录功能创建的
2. **测试环境**：数据创建时间集中在测试期间
3. **功能完整**：数据库结构支持所有设计的功能
4. **数据量小**：目前数据量很小，适合开发和测试

### 建议
1. **数据清理**：可以清理游客用户数据，重新开始
2. **功能测试**：可以创建一些测试任务来验证功能
3. **数据备份**：在正式使用前建议备份当前数据库
4. **监控配置**：可以配置一些基本的监控和告警规则

## 数据库管理命令

### 查看表结构
```bash
sqlite3 instance/app.db ".schema 表名"
```

### 查看表数据
```bash
sqlite3 instance/app.db "SELECT * FROM 表名;"
```

### 查看记录数
```bash
sqlite3 instance/app.db "SELECT COUNT(*) FROM 表名;"
```

### 备份数据库
```bash
cp instance/app.db instance/app.db.backup
```

### 重置数据库
```bash
rm instance/app.db
python reset_db.py
```
