import pytest
import os
from services.task_service import TaskService
from models.task_model import Task


class TestTaskService:
    """任務服務測試類"""

    def test_handle_upload_success(self, db_session, test_user, temp_file, mock_ai_processing):
        """測試文件上傳處理成功"""
        from io import BytesIO
        
        with open(temp_file, 'rb') as f:
            file_content = f.read()
        
        # 創建模擬文件對象，使用支持的圖片格式
        class MockFile:
            def __init__(self, content, filename):
                self.content = content
                self.filename = filename
            
            def read(self):
                return self.content
            
            def seek(self, offset, whence=0):
                pass
            
            def tell(self):
                return len(self.content)
            
            def save(self, path):
                with open(path, 'wb') as f:
                    f.write(self.content)
        
        mock_file = MockFile(file_content, 'test.jpg')
        
        task_id, file_path = TaskService.handle_upload(mock_file, test_user.id)
        
        assert task_id is not None
        assert file_path is not None
        
        # 驗證任務已創建
        task = Task.query.get(task_id)
        assert task is not None
        assert task.user_id == test_user.id
        assert task.status == 'uploaded'

    def test_get_status(self, db_session, test_task):
        """測試獲取任務狀態"""
        status = TaskService.get_status(test_task.id)
        
        assert status is not None
        # 檢查返回的字典包含任務信息
        assert 'ai_progress' in status
        assert 'conversion_progress' in status
        assert 'created_at' in status

    def test_get_status_nonexistent(self, db_session):
        """測試獲取不存在的任務狀態"""
        status = TaskService.get_status(999)
        assert status is None

    def test_get_result(self, db_session, test_task):
        """測試獲取任務結果"""
        result = TaskService.get_result(test_task.id)
        
        assert result is not None
        # 未完成的任務會返回錯誤信息
        assert 'error' in result or 'task' in result

    def test_get_result_nonexistent(self, db_session):
        """測試獲取不存在的任務結果"""
        result = TaskService.get_result(999)
        assert result is None

    def test_list_all_tasks(self, db_session, test_user, test_task):
        """測試獲取用戶任務列表"""
        tasks = TaskService.list_all_tasks(user_id=test_user.id)
        
        assert isinstance(tasks, list)
        # 應該包含測試任務
        assert len(tasks) >= 1

    def test_list_all_tasks_with_status(self, db_session, test_user):
        """測試根據狀態獲取任務"""
        tasks = TaskService.list_all_tasks(user_id=test_user.id, status='uploaded')
        
        assert isinstance(tasks, list)
        # 所有任務都應該是uploaded狀態
        for task in tasks:
            assert task['status'] == 'uploaded'

    def test_process_task_success(self, db_session, test_task, mock_ai_processing):
        """測試處理任務成功"""
        result = TaskService.process_task(test_task.id)
        
        # 實際返回的是任務對象，不是布爾值
        assert result is not None
        assert hasattr(result, 'id')
        
        # 驗證任務狀態已更新
        updated_task = Task.query.get(test_task.id)
        assert updated_task.status == 'ai_completed'

    def test_process_task_nonexistent(self, db_session):
        """測試處理不存在的任務"""
        with pytest.raises(ValueError, match='任務不存在'):
            TaskService.process_task(999)

    def test_process_task_invalid_status(self, db_session, test_user):
        """測試處理狀態無效的任務"""
        # 創建一個已完成的任務
        task = Task(
            photo_path='/tmp/test.obj',
            user_id=test_user.id,
            status='completed'
        )
        db_session.add(task)
        db_session.commit()
        
        with pytest.raises(ValueError, match='任務狀態不適合處理'):
            TaskService.process_task(task.id)

    def test_cancel_task_success(self, db_session, test_task):
        """測試取消任務成功"""
        result = TaskService.cancel_task(test_task.id)
        
        # 實際返回的是任務對象，不是布爾值
        assert result is not None
        assert hasattr(result, 'id')
        
        # 驗證任務狀態已更新
        updated_task = Task.query.get(test_task.id)
        assert updated_task.status == 'cancelled'

    def test_cancel_task_nonexistent(self, db_session):
        """測試取消不存在的任務"""
        with pytest.raises(ValueError, match='任務不存在'):
            TaskService.cancel_task(999)

    def test_cancel_task_completed(self, db_session, test_user):
        """測試取消已完成的任務"""
        task = Task(
            photo_path='/tmp/test.obj',
            user_id=test_user.id,
            status='completed'
        )
        db_session.add(task)
        db_session.commit()
        
        with pytest.raises(ValueError, match='任務已完成或已取消'):
            TaskService.cancel_task(task.id)

    def test_retry_task_success(self, db_session, test_user):
        """測試重試任務成功"""
        # 創建一個失敗的任務
        task = Task(
            photo_path='/tmp/failed_task.obj',
            user_id=test_user.id,
            status='failed'
        )
        db_session.add(task)
        db_session.commit()
        
        result = TaskService.retry_task(task.id)
        
        # 實際返回的是任務對象，不是布爾值
        assert result is not None
        assert hasattr(result, 'id')
        
        # 驗證任務狀態已重置
        updated_task = Task.query.get(task.id)
        assert updated_task.status == 'uploaded'

    def test_retry_task_not_failed(self, db_session, test_task):
        """測試重試非失敗狀態的任務"""
        with pytest.raises(ValueError, match='只有失敗的任務可以重試'):
            TaskService.retry_task(test_task.id)

    def test_auto_assign_printer(self, db_session, test_task, test_printer):
        """測試自動分配打印機"""
        TaskService._auto_assign_printer(test_task.id)
        
        # 驗證任務已分配打印機
        updated_task = Task.query.get(test_task.id)
        assert updated_task.printer_id == test_printer.printer_id

    def test_handle_upload_invalid_file(self, db_session, test_user):
        """測試上傳無效文件"""
        from io import BytesIO
        
        # 創建模擬無效文件
        class MockInvalidFile:
            def __init__(self):
                self.filename = 'test.txt'
            
            def read(self):
                return b'invalid content'
            
            def seek(self, offset, whence=0):
                pass
            
            def tell(self):
                return len(b'invalid content')
        
        mock_file = MockInvalidFile()
        
        with pytest.raises(ValueError):
            TaskService.handle_upload(mock_file, test_user.id)

    def test_handle_upload_no_user(self, db_session, temp_file):
        """測試無用戶上傳"""
        from io import BytesIO
        
        with open(temp_file, 'rb') as f:
            file_content = f.read()
        
        class MockFile:
            def __init__(self, content, filename):
                self.content = content
                self.filename = filename
            
            def read(self):
                return self.content
            
            def seek(self, offset, whence=0):
                pass
            
            def tell(self):
                return len(self.content)
            
            def save(self, path):
                with open(path, 'wb') as f:
                    f.write(self.content)
        
        mock_file = MockFile(file_content, 'test.jpg')
        
        task_id, file_path = TaskService.handle_upload(mock_file)
        
        assert task_id is not None
        assert file_path is not None
        
        # 驗證任務已創建但沒有用戶ID
        task = Task.query.get(task_id)
        assert task is not None
        assert task.user_id is None
        assert task.status == 'uploaded' 