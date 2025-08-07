import pytest
import json
import os
from io import BytesIO


class TestTaskAPI:
    """任務API集成測試類"""

    def test_upload_file_success(self, client, auth_headers, temp_file):
        """測試文件上傳成功"""
        with open(temp_file, 'rb') as f:
            file_content = f.read()
        
        data = {
            'task_name': 'Test Upload Task',
            'description': 'Test upload description'
        }
        
        files = {
            'file': (BytesIO(file_content), 'test.obj'),
            'data': (json.dumps(data), 'application/json')
        }
        
        response = client.post('/api/upload',
                             data=files,
                             headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data
        assert 'task_id' in data

    def test_upload_file_no_auth(self, client, temp_file):
        """測試文件上傳未認證"""
        with open(temp_file, 'rb') as f:
            file_content = f.read()
        
        data = {
            'task_name': 'Test Upload Task',
            'description': 'Test upload description'
        }
        
        files = {
            'file': (BytesIO(file_content), 'test.obj'),
            'data': (json.dumps(data), 'application/json')
        }
        
        response = client.post('/api/upload',
                             data=files)
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data

    def test_upload_file_invalid_format(self, client, auth_headers):
        """測試上傳無效格式文件"""
        data = {
            'task_name': 'Test Upload Task',
            'description': 'Test upload description'
        }
        
        files = {
            'file': (BytesIO(b'invalid content'), 'test.txt'),
            'data': (json.dumps(data), 'application/json')
        }
        
        response = client.post('/api/upload',
                             data=files,
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_upload_file_too_large(self, client, auth_headers):
        """測試上傳過大文件"""
        # 創建一個大文件（超過限制）
        large_content = b'x' * (20 * 1024 * 1024)  # 20MB
        
        data = {
            'task_name': 'Test Upload Task',
            'description': 'Test upload description'
        }
        
        files = {
            'file': (BytesIO(large_content), 'test.obj'),
            'data': (json.dumps(data), 'application/json')
        }
        
        response = client.post('/api/upload',
                             data=files,
                             headers=auth_headers)
        
        assert response.status_code == 413  # Request Entity Too Large

    def test_get_task_status(self, client, auth_headers, test_task):
        """測試獲取任務狀態"""
        response = client.get(f'/api/status/{test_task.id}',
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'task' in data
        assert data['task']['id'] == test_task.id
        assert 'status' in data['task']

    def test_get_task_status_nonexistent(self, client, auth_headers):
        """測試獲取不存在的任務狀態"""
        response = client.get('/api/status/999',
                            headers=auth_headers)
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_get_task_status_unauthorized(self, client, test_task):
        """測試獲取任務狀態未授權"""
        response = client.get(f'/api/status/{test_task.id}')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data

    def test_process_task_success(self, client, auth_headers, test_task, mock_ai_processing):
        """測試處理任務成功"""
        response = client.post(f'/api/process/{test_task.id}',
                             headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data

    def test_process_task_nonexistent(self, client, auth_headers):
        """測試處理不存在的任務"""
        response = client.post('/api/process/999',
                             headers=auth_headers)
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_process_task_unauthorized(self, client, test_task):
        """測試處理任務未授權"""
        response = client.post(f'/api/process/{test_task.id}')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data

    def test_cancel_task_success(self, client, auth_headers, test_task):
        """測試取消任務成功"""
        response = client.post(f'/api/cancel/{test_task.id}',
                             headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data

    def test_cancel_task_nonexistent(self, client, auth_headers):
        """測試取消不存在的任務"""
        response = client.post('/api/cancel/999',
                             headers=auth_headers)
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_retry_task_success(self, client, auth_headers, test_user):
        """測試重試任務成功"""
        # 創建一個失敗的任務
        task_data = {
            'user_id': test_user.id,
            'task_name': 'Failed Task',
            'description': 'Failed task description',
            'file_path': '/tmp/failed_task.obj',
            'status': 'failed'
        }
        
        from services.task_service import TaskService
        failed_task = TaskService.create_task(**task_data)
        
        response = client.post(f'/api/retry/{failed_task.id}',
                             headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data

    def test_retry_task_not_failed(self, client, auth_headers, test_task):
        """測試重試非失敗狀態的任務"""
        response = client.post(f'/api/retry/{test_task.id}',
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_get_user_tasks(self, client, auth_headers, test_user):
        """測試獲取用戶任務列表"""
        response = client.get('/api/tasks',
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'tasks' in data
        assert isinstance(data['tasks'], list)

    def test_get_user_tasks_unauthorized(self, client):
        """測試獲取用戶任務列表未授權"""
        response = client.get('/api/tasks')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data

    def test_get_task_details(self, client, auth_headers, test_task):
        """測試獲取任務詳情"""
        response = client.get(f'/api/task/{test_task.id}',
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'task' in data
        assert data['task']['id'] == test_task.id
        assert 'task_name' in data['task']
        assert 'description' in data['task']
        assert 'status' in data['task']

    def test_get_task_details_nonexistent(self, client, auth_headers):
        """測試獲取不存在的任務詳情"""
        response = client.get('/api/task/999',
                            headers=auth_headers)
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_get_task_details_unauthorized(self, client, test_task):
        """測試獲取任務詳情未授權"""
        response = client.get(f'/api/task/{test_task.id}')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data

    def test_update_task(self, client, auth_headers, test_task):
        """測試更新任務"""
        update_data = {
            'task_name': 'Updated Task Name',
            'description': 'Updated task description'
        }
        
        response = client.put(f'/api/task/{test_task.id}',
                            data=json.dumps(update_data),
                            content_type='application/json',
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data

    def test_update_task_nonexistent(self, client, auth_headers):
        """測試更新不存在的任務"""
        update_data = {
            'task_name': 'Updated Task Name'
        }
        
        response = client.put('/api/task/999',
                            data=json.dumps(update_data),
                            content_type='application/json',
                            headers=auth_headers)
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_delete_task_success(self, client, auth_headers, test_task):
        """測試刪除任務成功"""
        response = client.delete(f'/api/task/{test_task.id}',
                               headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'message' in data

    def test_delete_task_nonexistent(self, client, auth_headers):
        """測試刪除不存在的任務"""
        response = client.delete('/api/task/999',
                               headers=auth_headers)
        
        assert response.status_code == 404
        data = json.loads(response.data)
        assert 'error' in data

    def test_get_task_statistics(self, client, auth_headers, test_user):
        """測試獲取任務統計"""
        response = client.get('/api/tasks/statistics',
                            headers=auth_headers)
        
        assert response.status_code == 200
        data = json.loads(response.data)
        assert 'statistics' in data
        assert 'total_tasks' in data['statistics']
        assert 'status_distribution' in data['statistics']

    def test_get_task_statistics_unauthorized(self, client):
        """測試獲取任務統計未授權"""
        response = client.get('/api/tasks/statistics')
        
        assert response.status_code == 401
        data = json.loads(response.data)
        assert 'error' in data

    def test_rate_limiting_upload(self, client, auth_headers, temp_file):
        """測試上傳速率限制"""
        with open(temp_file, 'rb') as f:
            file_content = f.read()
        
        data = {
            'task_name': 'Test Upload Task',
            'description': 'Test upload description'
        }
        
        files = {
            'file': (BytesIO(file_content), 'test.obj'),
            'data': (json.dumps(data), 'application/json')
        }
        
        # 快速發送多個上傳請求
        for i in range(10):
            response = client.post('/api/upload',
                                 data=files,
                                 headers=auth_headers)
            if response.status_code == 429:  # Too Many Requests
                break
        
        # 至少應該有一個請求被限制
        assert any(response.status_code == 429 for response in [response])

    def test_input_validation_task_name(self, client, auth_headers, temp_file):
        """測試任務名稱輸入驗證"""
        with open(temp_file, 'rb') as f:
            file_content = f.read()
        
        # 任務名稱為空
        data = {
            'task_name': '',
            'description': 'Test upload description'
        }
        
        files = {
            'file': (BytesIO(file_content), 'test.obj'),
            'data': (json.dumps(data), 'application/json')
        }
        
        response = client.post('/api/upload',
                             data=files,
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data

    def test_file_size_validation(self, client, auth_headers):
        """測試文件大小驗證"""
        # 創建一個超過限制的文件
        large_content = b'x' * (20 * 1024 * 1024)  # 20MB
        
        data = {
            'task_name': 'Test Upload Task',
            'description': 'Test upload description'
        }
        
        files = {
            'file': (BytesIO(large_content), 'test.obj'),
            'data': (json.dumps(data), 'application/json')
        }
        
        response = client.post('/api/upload',
                             data=files,
                             headers=auth_headers)
        
        assert response.status_code == 413  # Request Entity Too Large

    def test_file_format_validation(self, client, auth_headers):
        """測試文件格式驗證"""
        data = {
            'task_name': 'Test Upload Task',
            'description': 'Test upload description'
        }
        
        # 上傳不支持的文件格式
        files = {
            'file': (BytesIO(b'test content'), 'test.txt'),
            'data': (json.dumps(data), 'application/json')
        }
        
        response = client.post('/api/upload',
                             data=files,
                             headers=auth_headers)
        
        assert response.status_code == 400
        data = json.loads(response.data)
        assert 'error' in data 