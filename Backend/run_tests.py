#!/usr/bin/env python3
"""
測試運行腳本
支持運行單元測試、集成測試或全部測試
"""

import sys
import os
import subprocess
import argparse
from pathlib import Path

# 添加項目根目錄到Python路徑
project_root = Path(__file__).parent
sys.path.insert(0, str(project_root))

def run_tests(test_type='all', verbose=False, coverage=False, parallel=False):
    """運行測試"""
    
    # 基本pytest命令
    cmd = ['python', '-m', 'pytest']
    
    # 添加測試路徑
    if test_type == 'unit':
        cmd.append('tests/unit/')
    elif test_type == 'integration':
        cmd.append('tests/integration/')
    else:
        cmd.append('tests/')
    
    # 添加選項
    if verbose:
        cmd.append('-v')
    
    if coverage:
        cmd.extend(['--cov=app', '--cov=services', '--cov=controllers', '--cov=models', '--cov-report=html', '--cov-report=term'])
    
    if parallel:
        cmd.extend(['-n', 'auto'])
    
    # 添加其他有用的選項
    cmd.extend([
        '--tb=short',  # 簡短的錯誤回溯
        '--strict-markers',  # 嚴格標記檢查
        '--disable-warnings',  # 禁用警告
        '--color=yes'  # 彩色輸出
    ])
    
    print(f"運行測試命令: {' '.join(cmd)}")
    print("=" * 50)
    
    try:
        result = subprocess.run(cmd, cwd=project_root, check=False)
        return result.returncode
    except KeyboardInterrupt:
        print("\n測試被用戶中斷")
        return 1
    except Exception as e:
        print(f"運行測試時發生錯誤: {e}")
        return 1

def run_specific_test(test_file, verbose=False):
    """運行特定測試文件"""
    cmd = ['python', '-m', 'pytest', test_file]
    
    if verbose:
        cmd.append('-v')
    
    cmd.extend([
        '--tb=short',
        '--strict-markers',
        '--disable-warnings',
        '--color=yes'
    ])
    
    print(f"運行特定測試: {' '.join(cmd)}")
    print("=" * 50)
    
    try:
        result = subprocess.run(cmd, cwd=project_root, check=False)
        return result.returncode
    except KeyboardInterrupt:
        print("\n測試被用戶中斷")
        return 1
    except Exception as e:
        print(f"運行測試時發生錯誤: {e}")
        return 1

def run_linting():
    """運行代碼檢查"""
    print("運行代碼檢查...")
    print("=" * 50)
    
    # 檢查是否安裝了flake8
    try:
        subprocess.run(['flake8', '--version'], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("警告: flake8 未安裝，跳過代碼檢查")
        print("安裝命令: pip install flake8")
        return 0
    
    cmd = ['flake8', '--max-line-length=120', '--ignore=E501,W503', '.']
    
    try:
        result = subprocess.run(cmd, cwd=project_root, check=False)
        return result.returncode
    except Exception as e:
        print(f"運行代碼檢查時發生錯誤: {e}")
        return 1

def run_security_check():
    """運行安全檢查"""
    print("運行安全檢查...")
    print("=" * 50)
    
    # 檢查是否安裝了bandit
    try:
        subprocess.run(['bandit', '--version'], check=True, capture_output=True)
    except (subprocess.CalledProcessError, FileNotFoundError):
        print("警告: bandit 未安裝，跳過安全檢查")
        print("安裝命令: pip install bandit")
        return 0
    
    cmd = ['bandit', '-r', '.', '-f', 'json', '-o', 'security_report.json']
    
    try:
        result = subprocess.run(cmd, cwd=project_root, check=False)
        if result.returncode == 0:
            print("安全檢查完成，未發現安全問題")
        else:
            print("安全檢查發現問題，請查看 security_report.json")
        return result.returncode
    except Exception as e:
        print(f"運行安全檢查時發生錯誤: {e}")
        return 1

def main():
    parser = argparse.ArgumentParser(description='運行3D打印後端系統測試')
    parser.add_argument('--type', '-t', choices=['unit', 'integration', 'all'], 
                       default='all', help='測試類型 (default: all)')
    parser.add_argument('--file', '-f', help='運行特定測試文件')
    parser.add_argument('--verbose', '-v', action='store_true', help='詳細輸出')
    parser.add_argument('--coverage', '-c', action='store_true', help='生成覆蓋率報告')
    parser.add_argument('--parallel', '-p', action='store_true', help='並行運行測試')
    parser.add_argument('--lint', '-l', action='store_true', help='運行代碼檢查')
    parser.add_argument('--security', '-s', action='store_true', help='運行安全檢查')
    parser.add_argument('--all-checks', '-a', action='store_true', help='運行所有檢查')
    
    args = parser.parse_args()
    
    # 檢查虛擬環境
    if not os.path.exists('.venv'):
        print("警告: 未找到虛擬環境 .venv")
        print("建議在虛擬環境中運行測試")
    
    # 運行特定測試文件
    if args.file:
        return run_specific_test(args.file, args.verbose)
    
    # 運行所有檢查
    if args.all_checks:
        print("運行所有檢查...")
        print("=" * 50)
        
        # 代碼檢查
        lint_result = run_linting()
        
        # 安全檢查
        security_result = run_security_check()
        
        # 測試
        test_result = run_tests(args.type, args.verbose, args.coverage, args.parallel)
        
        # 總結
        print("\n" + "=" * 50)
        print("檢查結果總結:")
        print(f"代碼檢查: {'通過' if lint_result == 0 else '失敗'}")
        print(f"安全檢查: {'通過' if security_result == 0 else '失敗'}")
        print(f"測試: {'通過' if test_result == 0 else '失敗'}")
        
        return max(lint_result, security_result, test_result)
    
    # 運行代碼檢查
    if args.lint:
        return run_linting()
    
    # 運行安全檢查
    if args.security:
        return run_security_check()
    
    # 運行測試
    return run_tests(args.type, args.verbose, args.coverage, args.parallel)

if __name__ == '__main__':
    exit_code = main()
    sys.exit(exit_code) 