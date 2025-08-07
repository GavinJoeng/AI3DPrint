#!/usr/bin/env python3
"""
數據庫重置腳本
"""

from flask import Flask
from config.config import Config
from models.base import db, init_db

def reset_database():
    """重置數據庫"""
    app = Flask(__name__)
    app.config.from_object(Config)
    
    # 初始化數據庫
    init_db(app)
    
    with app.app_context():
        # 刪除所有表
        db.drop_all()
        print("所有表已刪除")
        
        # 重新創建所有表
        db.create_all()
        print("所有表已重新創建")

if __name__ == '__main__':
    reset_database() 