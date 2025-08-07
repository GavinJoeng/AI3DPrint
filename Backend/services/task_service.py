import os
import time
import threading
from datetime import datetime
from models.task_model import Task
from models.base import db
from services.file_service import FileService
from services.printer_service import PrinterService
from services.notification_service import NotificationService
from utils.logger import logger
from config.config import Config


class TaskService:
    """任務管理服務"""
    
    @staticmethod
    def handle_upload(file, user_id=None):
        """處理文件上傳並創建任務"""
        try:
            # 驗證文件
            is_valid, message = FileService.validate_file(file)
            if not is_valid:
                raise ValueError(message)
            
            # 保存文件
            file_path = FileService.save_uploaded_file(file, user_id)
            
            # 創建任務
            task = Task(
                photo_path=file_path,
                user_id=user_id,
                status='uploaded'
            )
            
            db.session.add(task)
            db.session.commit()
            
            # 複製文件到AI處理文件夾
            ai_file_path = FileService.copy_to_ai_folder(file_path, task.task_uuid)
            
            # 啟動AI處理
            TaskService._start_ai_processing(task.id)
            
            logger.info(f"任務創建成功，ID: {task.id}, UUID: {task.task_uuid}")
            return task.id, file_path
            
        except Exception as e:
            db.session.rollback()
            logger.error(f"處理文件上傳失敗: {e}")
            raise
    
    @staticmethod
    def _start_ai_processing(task_id):
        """啟動AI處理（異步）"""
        def ai_processing_thread():
            try:
                # 創建應用程序上下文
                from flask import current_app
                with current_app.app_context():
                    task = Task.query.get(task_id)
                    if not task:
                        return
                    
                    # 更新狀態
                    task.status = 'ai_processing'
                    task.ai_started_at = datetime.utcnow()
                    db.session.commit()
                    
                    # 發送開始通知
                    if task.user_id:
                        NotificationService.create_task_status_notification(
                            task.user_id, task_id, 'ai_processing', 0
                        )
                    
                    logger.info(f"AI處理開始，任務ID: {task_id}")
                    
                    # 模擬AI處理過程
                    for progress in range(0, 101, 10):
                        time.sleep(2)  # 模擬處理時間
                        task.ai_progress = progress
                        db.session.commit()
                        
                        # 發送進度通知（每30%發送一次）
                        if task.user_id and progress % 30 == 0:
                            NotificationService.create_task_status_notification(
                                task.user_id, task_id, 'ai_processing', progress
                            )
                    
                    # AI處理完成
                    task.status = 'ai_completed'
                    task.ai_completed_at = datetime.utcnow()
                    task.ai_progress = 100
                    db.session.commit()
                    
                    # 發送完成通知
                    if task.user_id:
                        NotificationService.create_task_status_notification(
                            task.user_id, task_id, 'ai_completed', 100
                        )
                    
                    logger.info(f"AI處理完成，任務ID: {task_id}")
                    
                    # 檢查AI輸出文件
                    obj_path = FileService.check_ai_output(task.task_uuid)
                    if obj_path:
                        task.obj_path = obj_path
                        db.session.commit()
                        
                        # 開始文件轉換
                        TaskService._start_file_conversion(task_id)
                    else:
                        logger.warning(f"AI輸出文件未找到，任務ID: {task_id}")
                
            except Exception as e:
                logger.error(f"AI處理失敗，任務ID: {task_id}, 錯誤: {e}")
                try:
                    with current_app.app_context():
                        task = Task.query.get(task_id)
                        if task:
                            task.status = 'failed'
                            task.error_message = f"AI處理失敗: {str(e)}"
                            task.last_error_at = datetime.utcnow()
                            
                            # 發送錯誤通知
                            if task.user_id:
                                NotificationService.create_error_notification(
                                    task.user_id, f"AI處理失敗: {str(e)}", task_id
                                )
                            db.session.commit()
                except Exception as inner_e:
                    logger.error(f"處理錯誤時發生異常: {inner_e}")
        
        # 啟動異步線程
        thread = threading.Thread(target=ai_processing_thread)
        thread.daemon = True
        thread.start()

    @staticmethod
    def _process_ai_sync(task_id):
        """同步AI處理（用於測試）"""
        try:
            task = Task.query.get(task_id)
            if not task:
                return
            
            # 更新狀態
            task.status = 'ai_processing'
            task.ai_started_at = datetime.utcnow()
            db.session.commit()
            
            # 發送開始通知
            if task.user_id:
                NotificationService.create_task_status_notification(
                    task.user_id, task_id, 'ai_processing', 0
                )
            
            logger.info(f"AI處理開始，任務ID: {task_id}")
            
            # 模擬AI處理過程（快速）
            for progress in range(0, 101, 20):
                time.sleep(1)  # 快速處理
                task.ai_progress = progress
                db.session.commit()
                
                # 發送進度通知
                if task.user_id:
                    NotificationService.create_task_status_notification(
                        task.user_id, task_id, 'ai_processing', progress
                    )
            
            # AI處理完成
            task.status = 'ai_completed'
            task.ai_completed_at = datetime.utcnow()
            task.ai_progress = 100
            db.session.commit()
            
            # 發送完成通知
            if task.user_id:
                NotificationService.create_task_status_notification(
                    task.user_id, task_id, 'ai_completed', 100
                )
            
            logger.info(f"AI處理完成，任務ID: {task_id}")
            
            # 模擬AI輸出文件
            task.obj_path = f"./static/output_models/{task.task_uuid}/output.obj"
            db.session.commit()
            
            # 開始文件轉換
            TaskService._start_file_conversion(task_id)
            
        except Exception as e:
            logger.error(f"AI處理失敗，任務ID: {task_id}, 錯誤: {e}")
            task = Task.query.get(task_id)
            if task:
                task.status = 'failed'
                task.error_message = f"AI處理失敗: {str(e)}"
                task.last_error_at = datetime.utcnow()
                
                # 發送錯誤通知
                if task.user_id:
                    NotificationService.create_error_notification(
                        task.user_id, f"AI處理失敗: {str(e)}", task_id
                    )
                
                db.session.commit()
    
    @staticmethod
    def _start_file_conversion(task_id):
        """啟動文件轉換（異步）"""
        def conversion_thread():
            try:
                # 創建應用程序上下文
                from flask import current_app
                with current_app.app_context():
                    task = Task.query.get(task_id)
                    if not task or not task.obj_path:
                        return
                    
                    # 更新狀態
                    task.status = 'converting'
                    task.conversion_started_at = datetime.utcnow()
                    db.session.commit()
                    
                    # 發送開始通知
                    if task.user_id:
                        NotificationService.create_task_status_notification(
                            task.user_id, task_id, 'converting', 0
                        )
                    
                    logger.info(f"文件轉換開始，任務ID: {task_id}")
                    
                    # 轉換OBJ到STL
                    task.conversion_progress = 30
                    db.session.commit()
                    
                    stl_path = FileService.convert_obj_to_stl(task.obj_path, task.task_uuid)
                    task.stl_path = stl_path
                    task.conversion_progress = 60
                    db.session.commit()
                    
                    # 生成G-code
                    task.conversion_progress = 80
                    db.session.commit()
                    
                    gcode_path = FileService.generate_gcode(stl_path, task.task_uuid)
                    task.gcode_path = gcode_path
                    task.conversion_progress = 100
                    task.conversion_completed_at = datetime.utcnow()
                    task.status = 'ready_to_print'
                    db.session.commit()
                    
                    # 發送完成通知
                    if task.user_id:
                        NotificationService.create_task_status_notification(
                            task.user_id, task_id, 'ready_to_print', 100
                        )
                    
                    logger.info(f"文件轉換完成，任務ID: {task_id}")
                    
                    # 自動分配打印機
                    TaskService._auto_assign_printer(task_id)
                
            except Exception as e:
                logger.error(f"文件轉換失敗，任務ID: {task_id}, 錯誤: {e}")
                try:
                    with current_app.app_context():
                        task = Task.query.get(task_id)
                        if task:
                            task.status = 'failed'
                            task.error_message = f"文件轉換失敗: {str(e)}"
                            task.last_error_at = datetime.utcnow()
                            
                            # 發送錯誤通知
                            if task.user_id:
                                NotificationService.create_error_notification(
                                    task.user_id, f"文件轉換失敗: {str(e)}", task_id
                                )
                            
                            db.session.commit()
                except Exception as inner_e:
                    logger.error(f"處理錯誤時發生異常: {inner_e}")
        
        # 啟動異步線程
        thread = threading.Thread(target=conversion_thread)
        thread.daemon = True
        thread.start()
    
    @staticmethod
    def _auto_assign_printer(task_id):
        """自動分配打印機"""
        try:
            task = Task.query.get(task_id)
            if not task:
                return
            
            # 獲取可用打印機
            available_printers = PrinterService.get_available_printers()
            if not available_printers:
                logger.warning(f"沒有可用的打印機，任務ID: {task_id}")
                return
            
            # 選擇第一個可用打印機
            printer = available_printers[0]
            PrinterService.assign_task_to_printer(task_id, printer.printer_id)
            
            logger.info(f"任務 {task_id} 已自動分配給打印機 {printer.printer_id}")
            
        except Exception as e:
            logger.error(f"自動分配打印機失敗，任務ID: {task_id}, 錯誤: {e}")
    
    @staticmethod
    def get_status(task_id):
        """獲取任務狀態"""
        try:
            task = Task.query.get(task_id)
            if not task:
                return None
            
            return {
                'task_id': task.id,
                'task_uuid': task.task_uuid,
                'status': task.status,
                'ai_progress': task.ai_progress,
                'conversion_progress': task.conversion_progress,
                'print_progress': task.print_progress,
                'printer_id': task.printer_id,
                'printer_name': task.printer_name,
                'error_message': task.error_message,
                'created_at': task.created_at.isoformat() if task.created_at else None,
                'updated_at': task.updated_at.isoformat() if task.updated_at else None
            }
            
        except Exception as e:
            logger.error(f"獲取任務狀態失敗: {e}")
            return None
    
    @staticmethod
    def get_result(task_id):
        """獲取任務結果"""
        try:
            task = Task.query.get(task_id)
            if not task:
                return None
            
            if task.status != 'completed':
                return {'error': '任務尚未完成'}
            
            return {
                'task_id': task.id,
                'task_uuid': task.task_uuid,
                'status': task.status,
                'photo_path': task.photo_path,
                'obj_path': task.obj_path,
                'stl_path': task.stl_path,
                'gcode_path': task.gcode_path,
                'printer_id': task.printer_id,
                'printer_name': task.printer_name,
                'print_settings': task.print_settings,
                'estimated_time': task.estimated_time,
                'material_used': task.material_used,
                'created_at': task.created_at.isoformat() if task.created_at else None,
                'print_completed_at': task.print_completed_at.isoformat() if task.print_completed_at else None
            }
            
        except Exception as e:
            logger.error(f"獲取任務結果失敗: {e}")
            return None
    
    @staticmethod
    def list_all_tasks(user_id=None, status=None, limit=50):
        """獲取任務列表"""
        try:
            query = Task.query
            
            if user_id:
                query = query.filter_by(user_id=user_id)
            
            if status:
                query = query.filter_by(status=status)
            
            tasks = query.order_by(Task.created_at.desc()).limit(limit).all()
            
            return [task.to_dict() for task in tasks]
            
        except Exception as e:
            logger.error(f"獲取任務列表失敗: {e}")
            return []
    
    @staticmethod
    def process_task(task_id):
        """處理任務（手動觸發）"""
        try:
            task = Task.query.get(task_id)
            if not task:
                raise ValueError(f"任務不存在: {task_id}")
            
            if task.status == 'uploaded':
                # 直接開始AI處理（同步）
                TaskService._process_ai_sync(task_id)
            elif task.status == 'ai_completed':
                TaskService._start_file_conversion(task_id)
            elif task.status == 'ready_to_print':
                TaskService._auto_assign_printer(task_id)
            else:
                raise ValueError(f"任務狀態不適合處理: {task.status}")
            
            logger.info(f"任務處理觸發成功: {task_id}")
            return task
            
        except Exception as e:
            logger.error(f"任務處理失敗: {e}")
            raise
    
    @staticmethod
    def retry_task(task_id):
        """重試失敗的任務"""
        try:
            task = Task.query.get(task_id)
            if not task:
                raise ValueError(f"任務不存在: {task_id}")
            
            if task.status != 'failed':
                raise ValueError(f"只有失敗的任務可以重試")
            
            if task.retry_count >= task.max_retries:
                raise ValueError(f"任務已達到最大重試次數")
            
            # 重置任務狀態
            task.status = 'uploaded'
            task.retry_count += 1
            task.error_message = None
            task.error_code = None
            task.last_error_at = None
            db.session.commit()
            
            # 重新開始處理
            TaskService._start_ai_processing(task_id)
            
            logger.info(f"任務重試開始: {task_id}")
            return task
            
        except Exception as e:
            logger.error(f"任務重試失敗: {e}")
            raise
    
    @staticmethod
    def cancel_task(task_id):
        """取消任務"""
        try:
            task = Task.query.get(task_id)
            if not task:
                raise ValueError(f"任務不存在: {task_id}")
            
            if task.status in ['completed', 'cancelled']:
                raise ValueError(f"任務已完成或已取消")
            
            # 如果正在打印，取消打印任務
            if task.status in ['printing', 'paused'] and task.printer_id:
                PrinterService.cancel_print_job(task_id)
            else:
                task.status = 'cancelled'
                db.session.commit()
            
            logger.info(f"任務取消成功: {task_id}")
            return task
            
        except Exception as e:
            logger.error(f"任務取消失敗: {e}")
            raise