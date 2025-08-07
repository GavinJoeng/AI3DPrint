#!/usr/bin/env python3
"""
API文檔模塊測試腳本
"""

import requests
import json
import time
from datetime import datetime

# 服務器配置
BASE_URL = "http://localhost:5001"
ADMIN_TOKEN = None  # 需要先獲取管理員token

def get_admin_token():
    """獲取管理員token"""
    global ADMIN_TOKEN
    
    # 註冊管理員用戶
    admin_data = {
        "username": "admin_docs",
        "email": "admin@docs.com",
        "password": "admin123",
        "is_admin": True
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/user/register", json=admin_data)
        if response.status_code == 201:
            print("✅ 管理員用戶註冊成功")
        else:
            print(f"⚠️ 管理員用戶註冊失敗: {response.text}")
    except Exception as e:
        print(f"⚠️ 註冊管理員用戶時發生錯誤: {e}")
    
    # 登入獲取token
    login_data = {
        "username": "admin_docs",
        "password": "admin123"
    }
    
    try:
        response = requests.post(f"{BASE_URL}/api/user/login", json=login_data)
        if response.status_code == 200:
            data = response.json()
            ADMIN_TOKEN = data.get('token')
            print("✅ 管理員登入成功，獲取到token")
            return True
        else:
            print(f"❌ 管理員登入失敗: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 管理員登入時發生錯誤: {e}")
        return False

def test_api_docs_status():
    """測試API文檔狀態端點"""
    print("\n🔍 測試API文檔狀態...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/api-docs/status")
        if response.status_code == 200:
            data = response.json()
            print("✅ API文檔狀態獲取成功")
            print(f"   文檔目錄: {data.get('docs_directory')}")
            print(f"   生成文件數: {data.get('generated_files_count')}")
            
            files = data.get('files', {})
            for file_name, file_info in files.items():
                status = "✅ 存在" if file_info.get('exists') else "❌ 不存在"
                size = file_info.get('size_human', '0 B')
                print(f"   {file_name}: {status} ({size})")
            
            return True
        else:
            print(f"❌ 獲取API文檔狀態失敗: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 測試API文檔狀態時發生錯誤: {e}")
        return False

def test_generate_documentation():
    """測試生成API文檔"""
    print("\n📝 測試生成API文檔...")
    
    if not ADMIN_TOKEN:
        print("❌ 需要管理員token才能生成文檔")
        return False
    
    headers = {"Authorization": f"Bearer {ADMIN_TOKEN}"}
    
    try:
        response = requests.post(f"{BASE_URL}/api/api-docs/generate", headers=headers)
        if response.status_code == 200:
            data = response.json()
            print("✅ API文檔生成成功")
            print(f"   生成時間: {data.get('timestamp')}")
            print(f"   生成文件: {len(data.get('files', []))} 個")
            return True
        else:
            print(f"❌ 生成API文檔失敗: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 生成API文檔時發生錯誤: {e}")
        return False

def test_swagger_spec():
    """測試獲取Swagger規範"""
    print("\n📋 測試獲取Swagger規範...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/api-docs/swagger")
        if response.status_code == 200:
            data = response.json()
            print("✅ Swagger規範獲取成功")
            print(f"   API標題: {data.get('info', {}).get('title')}")
            print(f"   API版本: {data.get('info', {}).get('version')}")
            print(f"   路徑數量: {len(data.get('paths', {}))}")
            return True
        else:
            print(f"❌ 獲取Swagger規範失敗: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 獲取Swagger規範時發生錯誤: {e}")
        return False

def test_markdown_docs():
    """測試獲取Markdown文檔"""
    print("\n📄 測試獲取Markdown文檔...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/api-docs/markdown")
        if response.status_code == 200:
            data = response.json()
            print("✅ Markdown文檔獲取成功")
            print(f"   文件名: {data.get('filename')}")
            print(f"   文件大小: {data.get('size_human')}")
            print(f"   生成時間: {data.get('generated_at')}")
            return True
        else:
            print(f"❌ 獲取Markdown文檔失敗: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 獲取Markdown文檔時發生錯誤: {e}")
        return False

def test_html_docs():
    """測試獲取HTML文檔"""
    print("\n🌐 測試獲取HTML文檔...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/api-docs/html")
        if response.status_code == 200:
            print("✅ HTML文檔獲取成功")
            print(f"   內容類型: {response.headers.get('content-type')}")
            print(f"   內容長度: {len(response.content)} 字節")
            return True
        else:
            print(f"❌ 獲取HTML文檔失敗: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 獲取HTML文檔時發生錯誤: {e}")
        return False

def test_openapi_spec():
    """測試獲取OpenAPI規範"""
    print("\n🔧 測試獲取OpenAPI規範...")
    
    try:
        response = requests.get(f"{BASE_URL}/api/api-docs/openapi")
        if response.status_code == 200:
            data = response.json()
            print("✅ OpenAPI規範獲取成功")
            print(f"   OpenAPI版本: {data.get('openapi')}")
            print(f"   信息標題: {data.get('info', {}).get('title')}")
            return True
        else:
            print(f"❌ 獲取OpenAPI規範失敗: {response.text}")
            return False
    except Exception as e:
        print(f"❌ 獲取OpenAPI規範時發生錯誤: {e}")
        return False

def test_download_docs():
    """測試下載文檔"""
    print("\n⬇️ 測試下載文檔...")
    
    file_types = ['swagger', 'markdown', 'html']
    
    for file_type in file_types:
        try:
            response = requests.get(f"{BASE_URL}/api/api-docs/download/{file_type}")
            if response.status_code == 200:
                print(f"✅ {file_type}文檔下載成功")
                print(f"   文件名: {response.headers.get('content-disposition', '').split('filename=')[-1]}")
                print(f"   文件大小: {len(response.content)} 字節")
            else:
                print(f"❌ {file_type}文檔下載失敗: {response.text}")
        except Exception as e:
            print(f"❌ 下載{file_type}文檔時發生錯誤: {e}")

def main():
    """主測試函數"""
    print("🚀 開始測試API文檔模塊...")
    print(f"   測試時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}")
    print(f"   服務器地址: {BASE_URL}")
    
    # 檢查服務器是否運行
    try:
        response = requests.post(f"{BASE_URL}/api/user/guest", timeout=5)
        if response.status_code != 201:
            print("❌ 服務器未運行或無法訪問")
            return
        print("✅ 服務器連接正常")
    except Exception as e:
        print(f"❌ 無法連接到服務器: {e}")
        return
    
    # 獲取管理員token
    if not get_admin_token():
        print("❌ 無法獲取管理員token，部分測試將跳過")
    
    # 執行測試
    tests = [
        ("API文檔狀態", test_api_docs_status),
        ("生成API文檔", test_generate_documentation),
        ("Swagger規範", test_swagger_spec),
        ("Markdown文檔", test_markdown_docs),
        ("HTML文檔", test_html_docs),
        ("OpenAPI規範", test_openapi_spec),
        ("下載文檔", test_download_docs),
    ]
    
    passed = 0
    total = len(tests)
    
    for test_name, test_func in tests:
        try:
            if test_func():
                passed += 1
        except Exception as e:
            print(f"❌ {test_name}測試時發生未預期的錯誤: {e}")
    
    # 測試結果
    print(f"\n📊 測試結果: {passed}/{total} 通過")
    
    if passed == total:
        print("🎉 所有測試通過！API文檔模塊工作正常")
    else:
        print("⚠️ 部分測試失敗，請檢查相關功能")
    
    print(f"\n📖 可以訪問以下地址查看API文檔:")
    print(f"   Swagger UI: {BASE_URL}/api/docs")
    print(f"   API文檔狀態: {BASE_URL}/api/api-docs/status")

if __name__ == "__main__":
    main() 