import os
from flask import Blueprint, request, jsonify, send_file
from services.task_service import TaskService
from utils.logger import logger
from middlewares.auth_middleware import require_auth, validate_file_upload, rate_limit, sanitize_input, log_request

task_bp = Blueprint('task_bp', __name__)

@task_bp.route('/upload', methods=['POST'])
@require_auth
@validate_file_upload
@rate_limit(max_requests=10, window_seconds=60)  # 限制上傳頻率
@sanitize_input
@log_request
def upload():
    try:
        file = request.files['file']
        user = request.current_user
        
        task_id, photo_url = TaskService.handle_upload(file, user.id)
        logger.info(f"任務上傳完成，task_id: {task_id}")
        return jsonify({'task_id': task_id, 'photo_url': photo_url}), 200
        
    except ValueError as e:
        logger.warning(f"文件上傳失敗：{e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"文件上傳時發生錯誤：{e}")
        return jsonify({'error': 'Server error during upload'}), 500

@task_bp.route('/status/<int:task_id>', methods=['GET'])
@require_auth
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_status(task_id):
    try:
        status = TaskService.get_status(task_id)
        if status is None:
            return jsonify({'error': 'Task not found'}), 404
        return jsonify(status), 200
    except Exception as e:
        logger.error(f"獲取任務狀態時發生錯誤：{e}")
        return jsonify({'error': 'Server error during status retrieval'}), 500

@task_bp.route('/result/<int:task_id>', methods=['GET'])
@require_auth
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_result(task_id):
    try:
        result = TaskService.get_result(task_id)
        if result is None:
            return jsonify({'error': 'Task not found'}), 404
        return jsonify(result), 200
    except Exception as e:
        logger.error(f"獲取任務結果時發生錯誤：{e}")
        return jsonify({'error': 'Server error during result retrieval'}), 500

@task_bp.route('/tasks', methods=['GET'])
@require_auth
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def list_tasks():
    try:
        user = request.current_user
        status = request.args.get('status')
        limit = int(request.args.get('limit', 50))
        
        tasks = TaskService.list_all_tasks(user.id, status, limit)
        return jsonify({'tasks': tasks}), 200
    except Exception as e:
        logger.error(f"獲取任務列表時發生錯誤：{e}")
        return jsonify({'error': 'Server error during task listing'}), 500

@task_bp.route('/process/<int:task_id>', methods=['POST'])
@require_auth
@rate_limit(max_requests=20, window_seconds=60)
@sanitize_input
@log_request
def process_task(task_id):
    try:
        task = TaskService.process_task(task_id)
        return jsonify({
            'message': 'Task processing started',
            'task': task.to_dict()
        }), 200
    except ValueError as e:
        logger.warning(f"任務處理失敗：{e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"任務處理時發生錯誤：{e}")
        return jsonify({'error': 'Server error during task processing'}), 500

@task_bp.route('/retry/<int:task_id>', methods=['POST'])
@require_auth
@rate_limit(max_requests=10, window_seconds=60)
@log_request
def retry_task(task_id):
    try:
        task = TaskService.retry_task(task_id)
        return jsonify({
            'message': 'Task retry started',
            'task': task.to_dict()
        }), 200
    except ValueError as e:
        logger.warning(f"任務重試失敗：{e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"任務重試時發生錯誤：{e}")
        return jsonify({'error': 'Server error during task retry'}), 500

@task_bp.route('/cancel/<int:task_id>', methods=['POST'])
@require_auth
@rate_limit(max_requests=10, window_seconds=60)
@log_request
def cancel_task(task_id):
    try:
        task = TaskService.cancel_task(task_id)
        return jsonify({
            'message': 'Task cancelled successfully',
            'task': task.to_dict()
        }), 200
    except ValueError as e:
        logger.warning(f"任務取消失敗：{e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"任務取消時發生錯誤：{e}")
        return jsonify({'error': 'Server error during task cancellation'}), 500

@task_bp.route('/<int:task_id>', methods=['GET'])
@require_auth
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_task(task_id):
    try:
        from models.task_model import Task
        task = Task.query.get(task_id)
        
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        # 檢查權限（只能查看自己的任務）
        user = request.current_user
        if task.user_id != user.id and not user.is_admin:
            return jsonify({'error': '無權限查看此任務'}), 403
        
        return jsonify(task.to_dict()), 200
    except Exception as e:
        logger.error(f"獲取任務詳情時發生錯誤：{e}")
        return jsonify({'error': 'Server error during task retrieval'}), 500

@task_bp.route('/<int:task_id>/obj', methods=['GET'])
@require_auth
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def download_obj(task_id):
    """下載OBJ文件"""
    try:
        from models.task_model import Task
        task = Task.query.get(task_id)
        
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        # 檢查權限（只能下載自己的任務）
        user = request.current_user
        if task.user_id != user.id and not user.is_admin:
            return jsonify({'error': '無權限下載此文件'}), 403
        
        if not task.obj_path or not os.path.exists(task.obj_path):
            return jsonify({'error': 'OBJ文件不存在'}), 404
        
        # 返回文件
        return send_file(
            task.obj_path,
            as_attachment=True,
            download_name=f"model_{task.task_uuid}.obj",
            mimetype='application/octet-stream'
        )
        
    except Exception as e:
        logger.error(f"下載OBJ文件時發生錯誤：{e}")
        return jsonify({'error': 'Server error during file download'}), 500

@task_bp.route('/<int:task_id>/stl', methods=['GET'])
@require_auth
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def download_stl(task_id):
    """下載STL文件"""
    try:
        from models.task_model import Task
        task = Task.query.get(task_id)
        
        if not task:
            return jsonify({'error': 'Task not found'}), 404
        
        # 檢查權限（只能下載自己的任務）
        user = request.current_user
        if task.user_id != user.id and not user.is_admin:
            return jsonify({'error': '無權限下載此文件'}), 403
        
        if not task.stl_path or not os.path.exists(task.stl_path):
            return jsonify({'error': 'STL文件不存在'}), 404
        
        # 返回文件
        return send_file(
            task.stl_path,
            as_attachment=True,
            download_name=f"model_{task.task_uuid}.stl",
            mimetype='application/octet-stream'
        )
        
    except Exception as e:
        logger.error(f"下載STL文件時發生錯誤：{e}")
        return jsonify({'error': 'Server error during file download'}), 500