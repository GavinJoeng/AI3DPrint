"""
API文檔服務
提供API文檔管理的業務邏輯
"""

import os
import json
import shutil
from datetime import datetime
from utils.logger import logger
from docs.api_documentation import api_docs


class APIDocsService:
    """API文檔服務"""
    
    @staticmethod
    def generate_documentation():
        """生成API文檔"""
        try:
            logger.info("開始生成API文檔...")
            
            # 使用API文檔生成器生成文檔
            success = api_docs.generate_documentation()
            
            if success:
                logger.info("API文檔生成成功")
                return {
                    'success': True,
                    'message': 'API文檔生成成功',
                    'timestamp': datetime.now().isoformat(),
                    'files': APIDocsService._get_generated_files()
                }
            else:
                logger.error("API文檔生成失敗")
                return {
                    'success': False,
                    'message': 'API文檔生成失敗',
                    'timestamp': datetime.now().isoformat()
                }
                
        except Exception as e:
            logger.error(f"生成API文檔時發生錯誤: {e}")
            return {
                'success': False,
                'message': f'生成API文檔時發生錯誤: {str(e)}',
                'timestamp': datetime.now().isoformat()
            }
    
    @staticmethod
    def get_documentation_status():
        """獲取文檔狀態"""
        try:
            docs_dir = 'docs/api'
            files = {
                'swagger.json': os.path.join(docs_dir, 'swagger.json'),
                'api_documentation.md': os.path.join(docs_dir, 'api_documentation.md'),
                'api_documentation.html': os.path.join(docs_dir, 'api_documentation.html')
            }
            
            status = {}
            total_size = 0
            
            for name, path in files.items():
                if os.path.exists(path):
                    stat = os.stat(path)
                    file_size = stat.st_size
                    total_size += file_size
                    
                    status[name] = {
                        'exists': True,
                        'size': file_size,
                        'size_human': APIDocsService._format_file_size(file_size),
                        'modified': datetime.fromtimestamp(stat.st_mtime).isoformat(),
                        'modified_human': datetime.fromtimestamp(stat.st_mtime).strftime('%Y-%m-%d %H:%M:%S')
                    }
                else:
                    status[name] = {
                        'exists': False,
                        'size': 0,
                        'size_human': '0 B',
                        'modified': None,
                        'modified_human': None
                    }
            
            return {
                'status': 'success',
                'files': status,
                'total_size': total_size,
                'total_size_human': APIDocsService._format_file_size(total_size),
                'docs_directory': docs_dir,
                'generated_files_count': len([f for f in status.values() if f['exists']])
            }
            
        except Exception as e:
            logger.error(f"獲取文檔狀態時發生錯誤: {e}")
            return {
                'status': 'error',
                'message': f'獲取文檔狀態時發生錯誤: {str(e)}'
            }
    
    @staticmethod
    def get_swagger_spec():
        """獲取Swagger規範"""
        try:
            swagger_file = 'docs/api/swagger.json'
            
            if not os.path.exists(swagger_file):
                return {
                    'success': False,
                    'message': 'Swagger文檔不存在，請先生成文檔'
                }
            
            with open(swagger_file, 'r', encoding='utf-8') as f:
                swagger_data = json.load(f)
            
            return {
                'success': True,
                'data': swagger_data,
                'generated_at': datetime.fromtimestamp(os.path.getmtime(swagger_file)).isoformat()
            }
            
        except Exception as e:
            logger.error(f"獲取Swagger規範時發生錯誤: {e}")
            return {
                'success': False,
                'message': f'獲取Swagger規範時發生錯誤: {str(e)}'
            }
    
    @staticmethod
    def get_markdown_content():
        """獲取Markdown文檔內容"""
        try:
            md_file = 'docs/api/api_documentation.md'
            
            if not os.path.exists(md_file):
                return {
                    'success': False,
                    'message': 'Markdown文檔不存在，請先生成文檔'
                }
            
            with open(md_file, 'r', encoding='utf-8') as f:
                content = f.read()
            
            return {
                'success': True,
                'content': content,
                'filename': 'api_documentation.md',
                'generated_at': datetime.fromtimestamp(os.path.getmtime(md_file)).isoformat(),
                'size': len(content),
                'size_human': APIDocsService._format_file_size(len(content))
            }
            
        except Exception as e:
            logger.error(f"獲取Markdown文檔時發生錯誤: {e}")
            return {
                'success': False,
                'message': f'獲取Markdown文檔時發生錯誤: {str(e)}'
            }
    
    @staticmethod
    def export_openapi_spec():
        """導出OpenAPI規範"""
        try:
            spec = api_docs.export_openapi_spec()
            
            if spec:
                return {
                    'success': True,
                    'data': spec,
                    'exported_at': datetime.now().isoformat()
                }
            else:
                return {
                    'success': False,
                    'message': '無法生成OpenAPI規範'
                }
                
        except Exception as e:
            logger.error(f"導出OpenAPI規範時發生錯誤: {e}")
            return {
                'success': False,
                'message': f'導出OpenAPI規範時發生錯誤: {str(e)}'
            }
    
    @staticmethod
    def backup_documentation():
        """備份API文檔"""
        try:
            docs_dir = 'docs/api'
            backup_dir = f'docs/backup/{datetime.now().strftime("%Y%m%d_%H%M%S")}'
            
            if not os.path.exists(docs_dir):
                return {
                    'success': False,
                    'message': '文檔目錄不存在'
                }
            
            # 創建備份目錄
            os.makedirs(backup_dir, exist_ok=True)
            
            # 複製文件
            files_to_backup = [
                'swagger.json',
                'api_documentation.md',
                'api_documentation.html'
            ]
            
            backed_up_files = []
            for file_name in files_to_backup:
                src_path = os.path.join(docs_dir, file_name)
                dst_path = os.path.join(backup_dir, file_name)
                
                if os.path.exists(src_path):
                    shutil.copy2(src_path, dst_path)
                    backed_up_files.append(file_name)
            
            return {
                'success': True,
                'message': f'文檔備份成功，備份目錄: {backup_dir}',
                'backup_directory': backup_dir,
                'backed_up_files': backed_up_files,
                'backup_time': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"備份API文檔時發生錯誤: {e}")
            return {
                'success': False,
                'message': f'備份API文檔時發生錯誤: {str(e)}'
            }
    
    @staticmethod
    def cleanup_old_backups(keep_days=30):
        """清理舊的備份文件"""
        try:
            backup_base_dir = 'docs/backup'
            
            if not os.path.exists(backup_base_dir):
                return {
                    'success': True,
                    'message': '備份目錄不存在，無需清理'
                }
            
            cutoff_time = datetime.now().timestamp() - (keep_days * 24 * 3600)
            removed_dirs = []
            
            for item in os.listdir(backup_base_dir):
                item_path = os.path.join(backup_base_dir, item)
                
                if os.path.isdir(item_path):
                    # 檢查目錄創建時間
                    if os.path.getctime(item_path) < cutoff_time:
                        shutil.rmtree(item_path)
                        removed_dirs.append(item)
            
            return {
                'success': True,
                'message': f'清理完成，刪除了 {len(removed_dirs)} 個舊備份',
                'removed_directories': removed_dirs,
                'cleanup_time': datetime.now().isoformat()
            }
            
        except Exception as e:
            logger.error(f"清理舊備份時發生錯誤: {e}")
            return {
                'success': False,
                'message': f'清理舊備份時發生錯誤: {str(e)}'
            }
    
    @staticmethod
    def _get_generated_files():
        """獲取生成的文件列表"""
        docs_dir = 'docs/api'
        files = []
        
        if os.path.exists(docs_dir):
            for file_name in os.listdir(docs_dir):
                file_path = os.path.join(docs_dir, file_name)
                if os.path.isfile(file_path):
                    stat = os.stat(file_path)
                    files.append({
                        'name': file_name,
                        'path': file_path,
                        'size': stat.st_size,
                        'size_human': APIDocsService._format_file_size(stat.st_size),
                        'modified': datetime.fromtimestamp(stat.st_mtime).isoformat()
                    })
        
        return files
    
    @staticmethod
    def _format_file_size(size_bytes):
        """格式化文件大小"""
        if size_bytes == 0:
            return "0 B"
        
        size_names = ["B", "KB", "MB", "GB"]
        i = 0
        while size_bytes >= 1024 and i < len(size_names) - 1:
            size_bytes /= 1024.0
            i += 1
        
        return f"{size_bytes:.1f} {size_names[i]}"
    
    @staticmethod
    def get_documentation_stats():
        """獲取文檔統計信息"""
        try:
            status = APIDocsService.get_documentation_status()
            
            if status.get('status') != 'success':
                return status
            
            files = status['files']
            total_files = len(files)
            existing_files = len([f for f in files.values() if f['exists']])
            
            # 計算最後更新時間
            last_modified = None
            for file_info in files.values():
                if file_info['exists'] and file_info['modified']:
                    file_time = datetime.fromisoformat(file_info['modified'])
                    if last_modified is None or file_time > last_modified:
                        last_modified = file_time
            
            return {
                'success': True,
                'stats': {
                    'total_files': total_files,
                    'existing_files': existing_files,
                    'missing_files': total_files - existing_files,
                    'completion_rate': (existing_files / total_files * 100) if total_files > 0 else 0,
                    'total_size': status['total_size'],
                    'total_size_human': status['total_size_human'],
                    'last_modified': last_modified.isoformat() if last_modified else None,
                    'docs_directory': status['docs_directory']
                }
            }
            
        except Exception as e:
            logger.error(f"獲取文檔統計信息時發生錯誤: {e}")
            return {
                'success': False,
                'message': f'獲取文檔統計信息時發生錯誤: {str(e)}'
            } 