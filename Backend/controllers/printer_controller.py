from flask import Blueprint, request, jsonify
from services.printer_service import PrinterService
from middlewares.auth_middleware import require_auth, require_admin, rate_limit, sanitize_input, log_request
from utils.logger import logger

printer_bp = Blueprint('printer_bp', __name__)

@printer_bp.route('/register', methods=['POST'])
@require_admin
@rate_limit(max_requests=10, window_seconds=60)
@sanitize_input
@log_request
def register_printer():
    """註冊打印機"""
    try:
        data = request.get_json()
        
        required_fields = ['printer_id', 'name']
        for field in required_fields:
            if field not in data:
                return jsonify({'error': f'缺少必要字段: {field}'}), 400
        
        printer = PrinterService.register_printer(data)
        
        logger.info(f"打印機註冊成功: {printer.printer_id}")
        return jsonify({
            'message': '打印機註冊成功',
            'printer': printer.to_dict()
        }), 201
        
    except ValueError as e:
        logger.warning(f"打印機註冊失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"打印機註冊時發生錯誤: {e}")
        return jsonify({'error': 'Server error during printer registration'}), 500

@printer_bp.route('/status/<printer_id>', methods=['POST'])
@rate_limit(max_requests=100, window_seconds=60)
@sanitize_input
@log_request
def update_printer_status(printer_id):
    """更新打印機狀態（打印機調用）"""
    try:
        data = request.get_json()
        
        printer = PrinterService.update_printer_status(printer_id, data)
        
        logger.info(f"打印機狀態更新成功: {printer_id}")
        return jsonify({
            'message': '狀態更新成功',
            'printer': printer.to_dict()
        }), 200
        
    except ValueError as e:
        logger.warning(f"打印機狀態更新失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"打印機狀態更新時發生錯誤: {e}")
        return jsonify({'error': 'Server error during status update'}), 500

@printer_bp.route('/<printer_id>', methods=['GET'])
@require_auth
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_printer_status(printer_id):
    """獲取打印機狀態"""
    try:
        printer_data = PrinterService.get_printer_status(printer_id)
        
        if not printer_data:
            return jsonify({'error': '打印機不存在'}), 404
        
        return jsonify({
            'printer': printer_data
        }), 200
        
    except Exception as e:
        logger.error(f"獲取打印機狀態時發生錯誤: {e}")
        return jsonify({'error': 'Server error during status retrieval'}), 500

@printer_bp.route('/list', methods=['GET'])
@require_auth
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def list_printers():
    """獲取所有打印機列表"""
    try:
        printers = PrinterService.get_all_printers()
        
        return jsonify({
            'printers': printers
        }), 200
        
    except Exception as e:
        logger.error(f"獲取打印機列表時發生錯誤: {e}")
        return jsonify({'error': 'Server error during printer listing'}), 500

@printer_bp.route('/available', methods=['GET'])
@require_auth
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def get_available_printers():
    """獲取可用打印機"""
    try:
        material = request.args.get('material')
        format_type = request.args.get('format')
        
        printers = PrinterService.get_available_printers(material, format_type)
        
        return jsonify({
            'printers': [printer.to_dict() for printer in printers]
        }), 200
        
    except Exception as e:
        logger.error(f"獲取可用打印機時發生錯誤: {e}")
        return jsonify({'error': 'Server error during available printer retrieval'}), 500

@printer_bp.route('/assign/<int:task_id>', methods=['POST'])
@require_auth
@rate_limit(max_requests=20, window_seconds=60)
@sanitize_input
@log_request
def assign_task_to_printer(task_id):
    """將任務分配給打印機"""
    try:
        data = request.get_json()
        printer_id = data.get('printer_id')
        
        if not printer_id:
            return jsonify({'error': '缺少打印機ID'}), 400
        
        task = PrinterService.assign_task_to_printer(task_id, printer_id)
        
        logger.info(f"任務 {task_id} 已分配給打印機 {printer_id}")
        return jsonify({
            'message': '任務分配成功',
            'task': task.to_dict()
        }), 200
        
    except ValueError as e:
        logger.warning(f"任務分配失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"任務分配時發生錯誤: {e}")
        return jsonify({'error': 'Server error during task assignment'}), 500

@printer_bp.route('/print/<int:task_id>/start', methods=['POST'])
@require_auth
@rate_limit(max_requests=20, window_seconds=60)
@sanitize_input
@log_request
def start_print_job(task_id):
    """開始打印任務"""
    try:
        data = request.get_json()
        print_settings = data.get('print_settings')
        
        task = PrinterService.start_print_job(task_id, print_settings)
        
        logger.info(f"打印任務開始: {task_id}")
        return jsonify({
            'message': '打印任務開始',
            'task': task.to_dict()
        }), 200
        
    except ValueError as e:
        logger.warning(f"開始打印任務失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"開始打印任務時發生錯誤: {e}")
        return jsonify({'error': 'Server error during print job start'}), 500

@printer_bp.route('/print/<int:task_id>/pause', methods=['POST'])
@require_auth
@rate_limit(max_requests=20, window_seconds=60)
@log_request
def pause_print_job(task_id):
    """暫停打印任務"""
    try:
        task = PrinterService.pause_print_job(task_id)
        
        logger.info(f"打印任務暫停: {task_id}")
        return jsonify({
            'message': '打印任務已暫停',
            'task': task.to_dict()
        }), 200
        
    except ValueError as e:
        logger.warning(f"暫停打印任務失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"暫停打印任務時發生錯誤: {e}")
        return jsonify({'error': 'Server error during print job pause'}), 500

@printer_bp.route('/print/<int:task_id>/resume', methods=['POST'])
@require_auth
@rate_limit(max_requests=20, window_seconds=60)
@log_request
def resume_print_job(task_id):
    """恢復打印任務"""
    try:
        task = PrinterService.resume_print_job(task_id)
        
        logger.info(f"打印任務恢復: {task_id}")
        return jsonify({
            'message': '打印任務已恢復',
            'task': task.to_dict()
        }), 200
        
    except ValueError as e:
        logger.warning(f"恢復打印任務失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"恢復打印任務時發生錯誤: {e}")
        return jsonify({'error': 'Server error during print job resume'}), 500

@printer_bp.route('/print/<int:task_id>/cancel', methods=['POST'])
@require_auth
@rate_limit(max_requests=20, window_seconds=60)
@log_request
def cancel_print_job(task_id):
    """取消打印任務"""
    try:
        task = PrinterService.cancel_print_job(task_id)
        
        logger.info(f"打印任務取消: {task_id}")
        return jsonify({
            'message': '打印任務已取消',
            'task': task.to_dict()
        }), 200
        
    except ValueError as e:
        logger.warning(f"取消打印任務失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"取消打印任務時發生錯誤: {e}")
        return jsonify({'error': 'Server error during print job cancellation'}), 500

@printer_bp.route('/print/<int:task_id>/complete', methods=['POST'])
@rate_limit(max_requests=20, window_seconds=60)
@log_request
def complete_print_job(task_id):
    """完成打印任務（打印機調用）"""
    try:
        task = PrinterService.complete_print_job(task_id)
        
        logger.info(f"打印任務完成: {task_id}")
        return jsonify({
            'message': '打印任務完成',
            'task': task.to_dict()
        }), 200
        
    except ValueError as e:
        logger.warning(f"完成打印任務失敗: {e}")
        return jsonify({'error': str(e)}), 400
    except Exception as e:
        logger.error(f"完成打印任務時發生錯誤: {e}")
        return jsonify({'error': 'Server error during print job completion'}), 500 