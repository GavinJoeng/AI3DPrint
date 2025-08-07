from models.task_model import Task
from models.base import db
from sqlalchemy.exc import SQLAlchemyError
from exceptions.pipeline_exceptions import TaskNotFoundException, TaskDatabaseException
from utils.logger import logger  # ✅ 加入 logger 支援

class TaskDAO:

    @staticmethod
    def create_task(photo_path: str, status: str = 'waiting', model_path: str = None):
        """
        建立新任務
        """
        try:
            task = Task(
                photo_path=photo_path,
                model_path=model_path,
                status=status
            )
            db.session.add(task)
            db.session.commit()
            logger.info(f"[CREATE] Task created successfully with ID: {task.id}")
            return task
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"[CREATE] Failed to create task: {e}")
            raise TaskDatabaseException("Failed to create task", detail=str(e))

    @staticmethod
    def get_task(task_id: int):
        """
        依任務 ID 取得任務資料
        """
        task = Task.query.get(task_id)
        if not task:
            logger.warning(f"[GET] Task not found: ID {task_id}")
            raise TaskNotFoundException(f"Task {task_id} not found.")
        return task

    @staticmethod
    def update_task_status(task_id: int, status: str, model_path: str = None):
        """
        更新任務狀態與模型路徑（可選）
        """
        task = Task.query.get(task_id)
        if not task:
            logger.warning(f"[UPDATE] Task not found: ID {task_id}")
            raise TaskNotFoundException(f"Task {task_id} not found.")
        try:
            task.status = status
            if model_path:
                task.model_path = model_path
            db.session.commit()
            logger.info(f"[UPDATE] Task updated: ID {task_id}, status={status}, model_path={model_path}")
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"[UPDATE] Failed to update task {task_id}: {e}")
            raise TaskDatabaseException("Failed to update task status", detail=str(e))

    @staticmethod
    def get_all_tasks():
        """
        取得所有任務（依建立時間倒序排列）
        """
        try:
            tasks = Task.query.order_by(Task.created_at.desc()).all()
            logger.info(f"[LIST] Retrieved all tasks: total={len(tasks)}")
            return tasks
        except SQLAlchemyError as e:
            logger.error(f"[LIST] Failed to retrieve tasks: {e}")
            raise TaskDatabaseException("Failed to retrieve tasks", detail=str(e))

    @staticmethod
    def get_pending_tasks(limit=10):
        """
        取得等待處理的任務（限制數量）
        """
        try:
            tasks = Task.query.filter_by(status='waiting') \
                .order_by(Task.created_at.asc()).limit(limit).all()
            logger.info(f"[PENDING] Retrieved pending tasks: count={len(tasks)}")
            return tasks
        except SQLAlchemyError as e:
            logger.error(f"[PENDING] Failed to get pending tasks: {e}")
            raise TaskDatabaseException("Failed to get pending tasks", detail=str(e))

    @staticmethod
    def record_task_error(task_id: int, error_message: str = None):
        """
        將任務標記為錯誤狀態，並記錄錯誤訊息
        """
        task = Task.query.get(task_id)
        if not task:
            logger.warning(f"[ERROR] Task not found for error logging: ID {task_id}")
            raise TaskNotFoundException(f"Task {task_id} not found.")
        try:
            task.status = 'error'
            task.model_path = error_message or 'error'
            db.session.commit()
            logger.info(f"[ERROR] Task {task_id} marked as error. Message: {error_message}")
        except SQLAlchemyError as e:
            db.session.rollback()
            logger.error(f"[ERROR] Failed to mark task {task_id} as error: {e}")
            raise TaskDatabaseException("Failed to record task error", detail=str(e))