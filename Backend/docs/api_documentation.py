"""
API文檔生成模塊
自動生成Swagger風格的API文檔
"""

import json
import os
from datetime import datetime
from utils.logger import logger


class APIDocumentationGenerator:
    """API文檔生成器"""
    
    def __init__(self, app=None):
        self.app = app
        
        if app:
            self.init_app(app)
    
    def init_app(self, app):
        """初始化應用程序"""
        self.app = app
        logger.info("API文檔生成器初始化完成")
    
    def _generate_swagger_spec(self):
        """生成Swagger規範"""
        return {
            "openapi": "3.0.0",
            "info": {
                "title": "3D打印服務API",
                "description": "3D打印服務的RESTful API文檔",
                "version": "1.0.0",
                "contact": {
                    "name": "API Support",
                    "email": "support@3dprint.com"
                }
            },
            "servers": [
                {
                    "url": "http://localhost:5001",
                    "description": "開發服務器"
                }
            ],
            "security": [
                {
                    "bearerAuth": []
                }
            ],
            "components": {
                "securitySchemes": {
                    "bearerAuth": {
                        "type": "http",
                        "scheme": "bearer",
                        "bearerFormat": "JWT"
                    }
                },
                "schemas": {
                    "User": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "integer", "description": "用戶ID"},
                            "username": {"type": "string", "description": "用戶名"},
                            "email": {"type": "string", "description": "郵箱"},
                            "phone": {"type": "string", "description": "電話"},
                            "is_active": {"type": "boolean", "description": "是否激活"},
                            "is_admin": {"type": "boolean", "description": "是否管理員"},
                            "is_guest": {"type": "boolean", "description": "是否遊客"},
                            "created_at": {"type": "string", "format": "date-time", "description": "創建時間"}
                        }
                    },
                    "Task": {
                        "type": "object",
                        "properties": {
                            "id": {"type": "integer", "description": "任務ID"},
                            "task_uuid": {"type": "string", "description": "任務UUID"},
                            "user_id": {"type": "integer", "description": "用戶ID"},
                            "status": {"type": "string", "description": "任務狀態"},
                            "ai_progress": {"type": "integer", "description": "AI處理進度"},
                            "conversion_progress": {"type": "integer", "description": "轉換進度"},
                            "print_progress": {"type": "integer", "description": "打印進度"},
                            "created_at": {"type": "string", "format": "date-time", "description": "創建時間"}
                        }
                    }
                }
            },
            "paths": {
                "/api/user/register": {
                    "post": {
                        "summary": "用戶註冊",
                        "description": "註冊新用戶",
                        "requestBody": {
                            "required": True,
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "username": {"type": "string", "required": True},
                                            "email": {"type": "string"},
                                            "phone": {"type": "string"},
                                            "password": {"type": "string"},
                                            "is_admin": {"type": "boolean"}
                                        }
                                    }
                                }
                            }
                        },
                        "responses": {
                            "201": {
                                "description": "註冊成功",
                                "content": {
                                    "application/json": {
                                        "schema": {"$ref": "#/components/schemas/User"}
                                    }
                                }
                            },
                            "400": {"description": "註冊失敗"}
                        }
                    }
                },
                "/api/user/login": {
                    "post": {
                        "summary": "用戶登入",
                        "description": "用戶登入獲取token",
                        "requestBody": {
                            "required": True,
                            "content": {
                                "application/json": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "username": {"type": "string", "required": True},
                                            "password": {"type": "string", "required": True}
                                        }
                                    }
                                }
                            }
                        },
                        "responses": {
                            "200": {
                                "description": "登入成功",
                                "content": {
                                    "application/json": {
                                        "schema": {"$ref": "#/components/schemas/User"}
                                    }
                                }
                            },
                            "401": {"description": "登入失敗"}
                        }
                    }
                },
                "/api/upload": {
                    "post": {
                        "summary": "上傳文件",
                        "description": "上傳圖片文件創建任務",
                        "requestBody": {
                            "required": True,
                            "content": {
                                "multipart/form-data": {
                                    "schema": {
                                        "type": "object",
                                        "properties": {
                                            "file": {
                                                "type": "string",
                                                "format": "binary",
                                                "description": "圖片文件"
                                            }
                                        }
                                    }
                                }
                            }
                        },
                        "responses": {
                            "200": {
                                "description": "上傳成功",
                                "content": {
                                    "application/json": {
                                        "schema": {"$ref": "#/components/schemas/Task"}
                                    }
                                }
                            },
                            "400": {"description": "上傳失敗"}
                        }
                    }
                },
                "/api/status/{task_id}": {
                    "get": {
                        "summary": "獲取任務狀態",
                        "description": "獲取指定任務的處理狀態",
                        "parameters": [
                            {
                                "name": "task_id",
                                "in": "path",
                                "required": True,
                                "schema": {"type": "integer"},
                                "description": "任務ID"
                            }
                        ],
                        "responses": {
                            "200": {
                                "description": "獲取成功",
                                "content": {
                                    "application/json": {
                                        "schema": {"$ref": "#/components/schemas/Task"}
                                    }
                                }
                            },
                            "404": {"description": "任務不存在"}
                        }
                    }
                }
            }
        }
    
    def generate_documentation(self):
        """生成API文檔"""
        try:
            logger.info("開始生成API文檔...")
            
            # 生成Swagger JSON
            swagger_json = self._generate_swagger_spec()
            
            # 保存到文件
            docs_dir = os.path.join(os.path.dirname(__file__), 'api')
            os.makedirs(docs_dir, exist_ok=True)
            
            # 保存Swagger JSON
            swagger_file = os.path.join(docs_dir, 'swagger.json')
            with open(swagger_file, 'w', encoding='utf-8') as f:
                json.dump(swagger_json, f, indent=2, ensure_ascii=False)
            
            # 生成Markdown文檔
            markdown_file = os.path.join(docs_dir, 'api_documentation.md')
            self._generate_markdown_docs(markdown_file, swagger_json)
            
            # 生成HTML文檔
            html_file = os.path.join(docs_dir, 'api_documentation.html')
            self._generate_html_docs(html_file, swagger_json)
            
            logger.info(f"API文檔生成成功: {docs_dir}")
            return True
            
        except Exception as e:
            logger.error(f"生成API文檔失敗: {e}")
            return False
    
    def _generate_markdown_docs(self, file_path, swagger_json):
        """生成Markdown文檔"""
        try:
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write("# 3D打印服務API文檔\n\n")
                f.write(f"生成時間: {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}\n\n")
                f.write(f"API版本: {swagger_json.get('info', {}).get('version', '1.0')}\n\n")
                
                f.write("## 概述\n\n")
                f.write(f"{swagger_json.get('info', {}).get('description', '')}\n\n")
                
                f.write("## 認證\n\n")
                f.write("所有API都需要JWT認證，請在請求頭中包含：\n")
                f.write("```\nAuthorization: Bearer <your_jwt_token>\n```\n\n")
                
                f.write("## API端點\n\n")
                
                # 遍歷所有路徑
                for path, methods in swagger_json.get('paths', {}).items():
                    f.write(f"### {path}\n\n")
                    
                    for method, details in methods.items():
                        method_upper = method.upper()
                        summary = details.get('summary', '')
                        description = details.get('description', '')
                        
                        f.write(f"#### {method_upper} {path}\n\n")
                        if summary:
                            f.write(f"**摘要**: {summary}\n\n")
                        if description:
                            f.write(f"**描述**: {description}\n\n")
                        
                        # 參數
                        parameters = details.get('parameters', [])
                        if parameters:
                            f.write("**參數**:\n\n")
                            f.write("| 名稱 | 類型 | 必填 | 描述 |\n")
                            f.write("|------|------|------|------|\n")
                            for param in parameters:
                                name = param.get('name', '')
                                param_type = param.get('type', '')
                                required = '是' if param.get('required', False) else '否'
                                desc = param.get('description', '')
                                f.write(f"| {name} | {param_type} | {required} | {desc} |\n")
                            f.write("\n")
                        
                        # 響應
                        responses = details.get('responses', {})
                        if responses:
                            f.write("**響應**:\n\n")
                            f.write("| 狀態碼 | 描述 |\n")
                            f.write("|--------|------|\n")
                            for status, response in responses.items():
                                desc = response.get('description', '')
                                f.write(f"| {status} | {desc} |\n")
                            f.write("\n")
                        
                        f.write("---\n\n")
                
                logger.info(f"Markdown文檔生成成功: {file_path}")
                
        except Exception as e:
            logger.error(f"生成Markdown文檔失敗: {e}")
    
    def _generate_html_docs(self, file_path, swagger_json):
        """生成HTML文檔"""
        try:
            html_content = f"""
<!DOCTYPE html>
<html lang="zh-CN">
<head>
    <meta charset="UTF-8">
    <meta name="viewport" content="width=device-width, initial-scale=1.0">
    <title>3D打印服務API文檔</title>
    <style>
        body {{
            font-family: -apple-system, BlinkMacSystemFont, 'Segoe UI', Roboto, sans-serif;
            line-height: 1.6;
            margin: 0;
            padding: 20px;
            background-color: #f5f5f5;
        }}
        .container {{
            max-width: 1200px;
            margin: 0 auto;
            background: white;
            padding: 30px;
            border-radius: 8px;
            box-shadow: 0 2px 10px rgba(0,0,0,0.1);
        }}
        h1 {{
            color: #333;
            border-bottom: 3px solid #007bff;
            padding-bottom: 10px;
        }}
        h2 {{
            color: #555;
            margin-top: 30px;
        }}
        h3 {{
            color: #666;
            background-color: #f8f9fa;
            padding: 10px;
            border-left: 4px solid #007bff;
        }}
        .endpoint {{
            background-color: #f8f9fa;
            border: 1px solid #dee2e6;
            border-radius: 5px;
            padding: 15px;
            margin: 15px 0;
        }}
        .method {{
            display: inline-block;
            padding: 4px 8px;
            border-radius: 3px;
            font-weight: bold;
            margin-right: 10px;
        }}
        .get {{ background-color: #28a745; color: white; }}
        .post {{ background-color: #007bff; color: white; }}
        .put {{ background-color: #ffc107; color: black; }}
        .delete {{ background-color: #dc3545; color: white; }}
        table {{
            width: 100%;
            border-collapse: collapse;
            margin: 15px 0;
        }}
        th, td {{
            border: 1px solid #dee2e6;
            padding: 8px 12px;
            text-align: left;
        }}
        th {{
            background-color: #f8f9fa;
            font-weight: bold;
        }}
        .info {{
            background-color: #d1ecf1;
            border: 1px solid #bee5eb;
            border-radius: 5px;
            padding: 15px;
            margin: 15px 0;
        }}
        code {{
            background-color: #f8f9fa;
            padding: 2px 4px;
            border-radius: 3px;
            font-family: 'Courier New', monospace;
        }}
    </style>
</head>
<body>
    <div class="container">
        <h1>3D打印服務API文檔</h1>
        
        <div class="info">
            <p><strong>生成時間:</strong> {datetime.now().strftime('%Y-%m-%d %H:%M:%S')}</p>
            <p><strong>API版本:</strong> {swagger_json.get('info', {}).get('version', '1.0')}</p>
            <p><strong>描述:</strong> {swagger_json.get('info', {}).get('description', '')}</p>
        </div>
        
        <h2>認證</h2>
        <p>所有API都需要JWT認證，請在請求頭中包含：</p>
        <code>Authorization: Bearer &lt;your_jwt_token&gt;</code>
        
        <h2>API端點</h2>
"""
            
            # 遍歷所有路徑
            for path, methods in swagger_json.get('paths', {}).items():
                html_content += f"""
        <div class="endpoint">
            <h3>{path}</h3>
"""
                
                for method, details in methods.items():
                    method_upper = method.upper()
                    summary = details.get('summary', '')
                    description = details.get('description', '')
                    
                    html_content += f"""
            <div class="endpoint">
                <span class="method {method}">{method_upper}</span>
                <strong>{path}</strong>
                <p><strong>摘要:</strong> {summary}</p>
                <p><strong>描述:</strong> {description}</p>
"""
                    
                    # 參數
                    parameters = details.get('parameters', [])
                    if parameters:
                        html_content += """
                <h4>參數</h4>
                <table>
                    <tr><th>名稱</th><th>類型</th><th>必填</th><th>描述</th></tr>
"""
                        for param in parameters:
                            name = param.get('name', '')
                            param_type = param.get('type', '')
                            required = '是' if param.get('required', False) else '否'
                            desc = param.get('description', '')
                            html_content += f"""
                    <tr><td>{name}</td><td>{param_type}</td><td>{required}</td><td>{desc}</td></tr>
"""
                        html_content += """
                </table>
"""
                    
                    # 響應
                    responses = details.get('responses', {})
                    if responses:
                        html_content += """
                <h4>響應</h4>
                <table>
                    <tr><th>狀態碼</th><th>描述</th></tr>
"""
                        for status, response in responses.items():
                            desc = response.get('description', '')
                            html_content += f"""
                    <tr><td>{status}</td><td>{desc}</td></tr>
"""
                        html_content += """
                </table>
"""
                    
                    html_content += """
            </div>
"""
                
                html_content += """
        </div>
"""
            
            html_content += """
    </div>
</body>
</html>
"""
            
            with open(file_path, 'w', encoding='utf-8') as f:
                f.write(html_content)
            
            logger.info(f"HTML文檔生成成功: {file_path}")
            
        except Exception as e:
            logger.error(f"生成HTML文檔失敗: {e}")
    
    def export_openapi_spec(self, file_path=None):
        """導出OpenAPI規範"""
        try:
            spec = self._generate_swagger_spec()
            
            if file_path:
                with open(file_path, 'w', encoding='utf-8') as f:
                    json.dump(spec, f, indent=2, ensure_ascii=False)
                logger.info(f"OpenAPI規範已導出到: {file_path}")
            
            return spec
            
        except Exception as e:
            logger.error(f"導出OpenAPI規範失敗: {e}")
            return None


# 創建全局實例
api_docs = APIDocumentationGenerator() 