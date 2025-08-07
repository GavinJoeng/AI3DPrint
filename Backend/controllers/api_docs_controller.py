"""
API文檔控制器
提供API文檔生成和查看功能
"""

from flask import Blueprint, request, jsonify, send_file
import os
import json
from datetime import datetime
from utils.logger import logger
from middlewares.auth_middleware import require_auth, require_admin
from services.api_docs_service import APIDocsService

api_docs_bp = Blueprint('api_docs_bp', __name__)

@api_docs_bp.route('/generate', methods=['POST'])
@require_auth
@require_admin
def generate_docs():
    """生成API文檔"""
    try:
        result = APIDocsService.generate_documentation()
        
        if result['success']:
            return jsonify({
                'message': 'API文檔生成成功',
                'timestamp': datetime.now().isoformat(),
                'files': result['files']
            }), 200
        else:
            return jsonify({'error': 'API文檔生成失敗'}), 500
            
    except Exception as e:
        logger.error(f"生成API文檔時發生錯誤: {e}")
        return jsonify({'error': f'生成API文檔時發生錯誤: {str(e)}'}), 500

@api_docs_bp.route('/swagger', methods=['GET'])
def get_swagger_docs():
    """獲取Swagger JSON文檔"""
    try:
        result = APIDocsService.get_swagger_spec()
        
        if result['success']:
            return jsonify(result['data']), 200
        else:
            return jsonify({'error': result['message']}), 404
            
    except Exception as e:
        logger.error(f"獲取Swagger文檔時發生錯誤: {e}")
        return jsonify({'error': f'獲取Swagger文檔時發生錯誤: {str(e)}'}), 500

@api_docs_bp.route('/markdown', methods=['GET'])
def get_markdown_docs():
    """獲取Markdown文檔"""
    try:
        result = APIDocsService.get_markdown_content()
        
        if result['success']:
            return jsonify({
                'content': result['content'],
                'filename': result['filename'],
                'generated_at': result['generated_at']
            }), 200
        else:
            return jsonify({'error': result['message']}), 404
            
    except Exception as e:
        logger.error(f"獲取Markdown文檔時發生錯誤: {e}")
        return jsonify({'error': f'獲取Markdown文檔時發生錯誤: {str(e)}'}), 500

@api_docs_bp.route('/html', methods=['GET'])
def get_html_docs():
    """獲取HTML文檔"""
    try:
        html_file = 'docs/api/api_documentation.html'
        
        if not os.path.exists(html_file):
            return jsonify({'error': 'HTML文檔不存在，請先生成文檔'}), 404
        
        return send_file(html_file, mimetype='text/html')
        
    except Exception as e:
        logger.error(f"獲取HTML文檔時發生錯誤: {e}")
        return jsonify({'error': f'獲取HTML文檔時發生錯誤: {str(e)}'}), 500

@api_docs_bp.route('/download/<file_type>', methods=['GET'])
def download_docs(file_type):
    """下載API文檔文件"""
    try:
        file_mapping = {
            'swagger': ('docs/api/swagger.json', 'application/json', 'swagger.json'),
            'markdown': ('docs/api/api_documentation.md', 'text/markdown', 'api_documentation.md'),
            'html': ('docs/api/api_documentation.html', 'text/html', 'api_documentation.html')
        }
        
        if file_type not in file_mapping:
            return jsonify({'error': '不支持的文件類型'}), 400
        
        file_path, mime_type, filename = file_mapping[file_type]
        
        if not os.path.exists(file_path):
            return jsonify({'error': f'{file_type}文檔不存在，請先生成文檔'}), 404
        
        return send_file(
            file_path,
            mimetype=mime_type,
            as_attachment=True,
            download_name=filename
        )
        
    except Exception as e:
        logger.error(f"下載API文檔時發生錯誤: {e}")
        return jsonify({'error': f'下載API文檔時發生錯誤: {str(e)}'}), 500

@api_docs_bp.route('/status', methods=['GET'])
def get_docs_status():
    """獲取文檔生成狀態"""
    try:
        result = APIDocsService.get_documentation_status()
        
        if result['status'] == 'success':
            return jsonify(result), 200
        else:
            return jsonify({'error': result['message']}), 500
            
    except Exception as e:
        logger.error(f"獲取文檔狀態時發生錯誤: {e}")
        return jsonify({'error': f'獲取文檔狀態時發生錯誤: {str(e)}'}), 500

@api_docs_bp.route('/openapi', methods=['GET'])
def get_openapi_spec():
    """獲取OpenAPI規範"""
    try:
        result = APIDocsService.export_openapi_spec()
        
        if result['success']:
            return jsonify(result['data']), 200
        else:
            return jsonify({'error': result['message']}), 500
            
    except Exception as e:
        logger.error(f"獲取OpenAPI規範時發生錯誤: {e}")
        return jsonify({'error': f'獲取OpenAPI規範時發生錯誤: {str(e)}'}), 500 