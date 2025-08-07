import requests
import json
from datetime import datetime
from models.printer_model import Printer
from models.task_model import Task
from models.base import db
from utils.logger import logger


class PrinterService:
    """打印機管理服務"""
    
    @staticmethod
    def register_printer(printer_data):
        """註冊打印機"""
        try:
            printer = Printer(
                printer_id=printer_data['printer_id'],
                name=printer_data['name'],
                model=printer_data.get('model'),
                location=printer_data.get('location'),
                ip_address=printer_data.get('ip_address'),
                port=printer_data.get('port'),
                api_key=printer_data.get('api_key'),
                max_build_volume=printer_data.get('max_build_volume'),
                supported_materials=json.dumps(printer_data.get('supported_materials', [])),
                supported_formats=json.dumps(printer_data.get('supported_formats', []))
            )
            
            db.session.add(printer)
            db.session.commit()
            
            logger.info(f"打印機註冊成功: {printer.printer_id}")
            return printer
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"打印機註冊失敗: {e}")
            raise
    
    @staticmethod
    def update_printer_status(printer_id, status_data):
        """更新打印機狀態"""
        try:
            printer = Printer.query.filter_by(printer_id=printer_id).first()
            if not printer:
                raise ValueError(f"打印機不存在: {printer_id}")
            
            # 更新狀態信息
            printer.status = status_data.get('status', printer.status)
            printer.temperature = status_data.get('temperature')
            printer.target_temperature = status_data.get('target_temperature')
            printer.print_progress = status_data.get('print_progress', 0)
            printer.estimated_time_left = status_data.get('estimated_time_left')
            printer.error_message = status_data.get('error_message')
            printer.error_code = status_data.get('error_code')
            printer.last_seen = datetime.utcnow()
            
            # 如果打印完成，更新統計信息
            if status_data.get('status') == 'online' and printer.status == 'printing':
                printer.total_prints += 1
                printer.successful_prints += 1
                printer.current_task_id = None
                printer.current_job_id = None
            
            db.session.commit()
            
            logger.info(f"打印機狀態更新成功: {printer_id}")
            return printer
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"打印機狀態更新失敗: {e}")
            raise
    
    @staticmethod
    def get_available_printers(material=None, format_type=None):
        """獲取可用的打印機"""
        try:
            printers = Printer.query.filter_by(status='online').all()
            available_printers = []
            
            for printer in printers:
                if printer.is_available() and printer.can_print(material, format_type):
                    available_printers.append(printer)
            
            return available_printers
            
        except Exception as e:
            logger.error(f"獲取可用打印機失敗: {e}")
            return []
    
    @staticmethod
    def assign_task_to_printer(task_id, printer_id):
        """將任務分配給打印機"""
        try:
            task = Task.query.get(task_id)
            printer = Printer.query.filter_by(printer_id=printer_id).first()
            
            if not task:
                raise ValueError(f"任務不存在: {task_id}")
            if not printer:
                raise ValueError(f"打印機不存在: {printer_id}")
            if not printer.is_available():
                raise ValueError(f"打印機不可用: {printer_id}")
            
            # 分配任務
            task.printer_id = printer_id
            task.printer_name = printer.name
            task.status = 'queued'
            printer.current_task_id = task_id
            
            db.session.commit()
            
            logger.info(f"任務 {task_id} 已分配給打印機 {printer_id}")
            return task
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"任務分配失敗: {e}")
            raise
    
    @staticmethod
    def start_print_job(task_id, print_settings=None):
        """開始打印任務"""
        try:
            task = Task.query.get(task_id)
            if not task:
                raise ValueError(f"任務不存在: {task_id}")
            
            printer = Printer.query.filter_by(printer_id=task.printer_id).first()
            if not printer:
                raise ValueError(f"打印機不存在: {task.printer_id}")
            
            # 更新任務狀態
            task.status = 'printing'
            task.print_started_at = datetime.utcnow()
            task.print_settings = json.dumps(print_settings) if print_settings else None
            
            # 更新打印機狀態
            printer.status = 'printing'
            printer.current_job_id = f"job_{task.task_uuid}"
            
            db.session.commit()
            
            # 這裡應該調用實際的打印機API
            # PrinterService._send_to_printer(printer, task, print_settings)
            
            logger.info(f"打印任務開始: {task_id}")
            return task
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"開始打印任務失敗: {e}")
            raise
    
    @staticmethod
    def pause_print_job(task_id):
        """暫停打印任務"""
        try:
            task = Task.query.get(task_id)
            if not task:
                raise ValueError(f"任務不存在: {task_id}")
            
            printer = Printer.query.filter_by(printer_id=task.printer_id).first()
            if not printer:
                raise ValueError(f"打印機不存在: {task.printer_id}")
            
            # 更新狀態
            task.status = 'paused'
            printer.status = 'paused'
            
            db.session.commit()
            
            logger.info(f"打印任務暫停: {task_id}")
            return task
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"暫停打印任務失敗: {e}")
            raise
    
    @staticmethod
    def resume_print_job(task_id):
        """恢復打印任務"""
        try:
            task = Task.query.get(task_id)
            if not task:
                raise ValueError(f"任務不存在: {task_id}")
            
            printer = Printer.query.filter_by(printer_id=task.printer_id).first()
            if not printer:
                raise ValueError(f"打印機不存在: {task.printer_id}")
            
            # 更新狀態
            task.status = 'printing'
            printer.status = 'printing'
            
            db.session.commit()
            
            logger.info(f"打印任務恢復: {task_id}")
            return task
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"恢復打印任務失敗: {e}")
            raise
    
    @staticmethod
    def cancel_print_job(task_id):
        """取消打印任務"""
        try:
            task = Task.query.get(task_id)
            if not task:
                raise ValueError(f"任務不存在: {task_id}")
            
            printer = Printer.query.filter_by(printer_id=task.printer_id).first()
            if not printer:
                raise ValueError(f"打印機不存在: {task.printer_id}")
            
            # 更新狀態
            task.status = 'cancelled'
            printer.status = 'online'
            printer.current_task_id = None
            printer.current_job_id = None
            
            db.session.commit()
            
            logger.info(f"打印任務取消: {task_id}")
            return task
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"取消打印任務失敗: {e}")
            raise
    
    @staticmethod
    def complete_print_job(task_id):
        """完成打印任務"""
        try:
            task = Task.query.get(task_id)
            if not task:
                raise ValueError(f"任務不存在: {task_id}")
            
            printer = Printer.query.filter_by(printer_id=task.printer_id).first()
            if not printer:
                raise ValueError(f"打印機不存在: {task.printer_id}")
            
            # 更新狀態
            task.status = 'completed'
            task.print_completed_at = datetime.utcnow()
            task.print_progress = 100
            
            printer.status = 'online'
            printer.current_task_id = None
            printer.current_job_id = None
            printer.total_prints += 1
            printer.successful_prints += 1
            
            db.session.commit()
            
            logger.info(f"打印任務完成: {task_id}")
            return task
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"完成打印任務失敗: {e}")
            raise
    
    @staticmethod
    def get_printer_status(printer_id):
        """獲取打印機狀態"""
        try:
            printer = Printer.query.filter_by(printer_id=printer_id).first()
            if not printer:
                return None
            
            return printer.to_dict()
            
        except Exception as e:
            logger.error(f"獲取打印機狀態失敗: {e}")
            return None
    
    @staticmethod
    def get_all_printers():
        """獲取所有打印機"""
        try:
            printers = Printer.query.all()
            return [printer.to_dict() for printer in printers]
            
        except Exception as e:
            logger.error(f"獲取所有打印機失敗: {e}")
            return [] 