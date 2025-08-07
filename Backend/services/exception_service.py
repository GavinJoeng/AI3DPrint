import traceback
import threading
import time
from datetime import datetime, timedelta
from sqlalchemy import func, desc, and_
from models.exception_model import ExceptionLog, AlertRule, Alert
from models.base import db
from services.notification_service import NotificationService
from utils.logger import logger


class ExceptionService:
    """異常監視服務"""

    @staticmethod
    def log_exception(exception, severity='medium', user_id=None, task_id=None, 
                     order_id=None, printer_id=None, request_info=None, metadata=None, tags=None):
        """記錄異常"""
        try:
            # 獲取異常信息
            exception_type = type(exception).__name__
            exception_message = str(exception)
            exception_traceback = traceback.format_exc()

            # 解析請求信息
            request_method = None
            request_url = None
            request_ip = None
            user_agent = None

            if request_info:
                request_method = request_info.get('method')
                request_url = request_info.get('url')
                request_ip = request_info.get('ip')
                user_agent = request_info.get('user_agent')

            # 創建異常日誌
            exception_log = ExceptionLog(
                exception_type=exception_type,
                exception_message=exception_message,
                exception_traceback=exception_traceback,
                severity=severity,
                user_id=user_id,
                task_id=task_id,
                order_id=order_id,
                printer_id=printer_id,
                request_method=request_method,
                request_url=request_url,
                request_ip=request_ip,
                user_agent=user_agent,
                exception_data=metadata,
                tags=tags
            )

            db.session.add(exception_log)
            db.session.commit()

            logger.error(f"異常已記錄: {exception_type} - {exception_message}")

            # 檢查是否需要觸發警報
            ExceptionService._check_alert_rules(exception_log)

            return exception_log

        except Exception as e:
            db.session.rollback()
            logger.error(f"記錄異常失敗: {e}")
            return None

    @staticmethod
    def log_api_exception(exception, request, user_id=None, severity='medium'):
        """記錄API異常"""
        request_info = {
            'method': request.method,
            'url': request.url,
            'ip': request.remote_addr,
            'user_agent': request.headers.get('User-Agent')
        }

        return ExceptionService.log_exception(
            exception=exception,
            severity=severity,
            user_id=user_id,
            request_info=request_info,
            tags=['api', 'error']
        )

    @staticmethod
    def log_task_exception(exception, task_id, stage, severity='medium'):
        """記錄任務異常"""
        return ExceptionService.log_exception(
            exception=exception,
            severity=severity,
            task_id=task_id,
            metadata={'stage': stage},
            tags=['task', 'error']
        )

    @staticmethod
    def log_system_exception(exception, component, severity='medium'):
        """記錄系統異常"""
        return ExceptionService.log_exception(
            exception=exception,
            severity=severity,
            metadata={'component': component},
            tags=['system', 'error']
        )

    @staticmethod
    def get_exceptions(severity=None, status=None, user_id=None, 
                      start_time=None, end_time=None, limit=100):
        """獲取異常列表"""
        try:
            query = ExceptionLog.query

            if severity:
                query = query.filter_by(severity=severity)
            if status:
                query = query.filter_by(status=status)
            if user_id:
                query = query.filter_by(user_id=user_id)
            if start_time:
                query = query.filter(ExceptionLog.occurred_at >= start_time)
            if end_time:
                query = query.filter(ExceptionLog.occurred_at <= end_time)

            exceptions = query.order_by(desc(ExceptionLog.occurred_at)).limit(limit).all()
            return [exc.to_dict() for exc in exceptions]

        except Exception as e:
            logger.error(f"獲取異常列表失敗: {e}")
            return []

    @staticmethod
    def get_exception_summary(hours=24):
        """獲取異常摘要"""
        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(hours=hours)

            # 按嚴重程度統計
            severity_stats = db.session.query(
                ExceptionLog.severity,
                func.count(ExceptionLog.id).label('count')
            ).filter(
                and_(
                    ExceptionLog.occurred_at >= start_time,
                    ExceptionLog.occurred_at <= end_time
                )
            ).group_by(ExceptionLog.severity).all()

            # 按狀態統計
            status_stats = db.session.query(
                ExceptionLog.status,
                func.count(ExceptionLog.id).label('count')
            ).filter(
                and_(
                    ExceptionLog.occurred_at >= start_time,
                    ExceptionLog.occurred_at <= end_time
                )
            ).group_by(ExceptionLog.status).all()

            # 按類型統計
            type_stats = db.session.query(
                ExceptionLog.exception_type,
                func.count(ExceptionLog.id).label('count')
            ).filter(
                and_(
                    ExceptionLog.occurred_at >= start_time,
                    ExceptionLog.occurred_at <= end_time
                )
            ).group_by(ExceptionLog.exception_type).order_by(
                desc(func.count(ExceptionLog.id))
            ).limit(10).all()

            return {
                'period_hours': hours,
                'total_exceptions': sum(stat.count for stat in severity_stats),
                'severity_distribution': {stat.severity: stat.count for stat in severity_stats},
                'status_distribution': {stat.status: stat.count for stat in status_stats},
                'top_exception_types': [{'type': stat.exception_type, 'count': stat.count} for stat in type_stats]
            }

        except Exception as e:
            logger.error(f"獲取異常摘要失敗: {e}")
            return None

    @staticmethod
    def update_exception_status(exception_id, status, user_id=None):
        """更新異常狀態"""
        try:
            exception = ExceptionLog.query.get(exception_id)
            if not exception:
                return False

            exception.status = status
            if status in ['resolved', 'ignored']:
                exception.resolved_at = datetime.utcnow()

            db.session.commit()
            logger.info(f"異常狀態已更新: {exception_id} -> {status}")
            return True

        except Exception as e:
            db.session.rollback()
            logger.error(f"更新異常狀態失敗: {e}")
            return False

    @staticmethod
    def create_alert_rule(name, description, condition_type, condition_operator, 
                         condition_value, time_window_minutes=5, alert_channels=None, 
                         alert_message_template=None, is_active=True):
        """創建警報規則"""
        try:
            rule = AlertRule(
                name=name,
                description=description,
                condition_type=condition_type,
                condition_operator=condition_operator,
                condition_value=condition_value,
                time_window_minutes=time_window_minutes,
                alert_channels=alert_channels or ['email'],
                alert_message_template=alert_message_template,
                is_active=is_active
            )

            db.session.add(rule)
            db.session.commit()

            logger.info(f"警報規則已創建: {name}")
            return rule

        except Exception as e:
            db.session.rollback()
            logger.error(f"創建警報規則失敗: {e}")
            return None

    @staticmethod
    def get_alert_rules(is_active=None, is_enabled=None):
        """獲取警報規則列表"""
        try:
            query = AlertRule.query

            if is_active is not None:
                query = query.filter_by(is_active=is_active)
            if is_enabled is not None:
                query = query.filter_by(is_enabled=is_enabled)

            rules = query.order_by(desc(AlertRule.created_at)).all()
            return [rule.to_dict() for rule in rules]

        except Exception as e:
            logger.error(f"獲取警報規則失敗: {e}")
            return []

    @staticmethod
    def update_alert_rule(rule_id, **kwargs):
        """更新警報規則"""
        try:
            rule = AlertRule.query.get(rule_id)
            if not rule:
                return False

            for key, value in kwargs.items():
                if hasattr(rule, key):
                    setattr(rule, key, value)

            rule.updated_at = datetime.utcnow()
            db.session.commit()

            logger.info(f"警報規則已更新: {rule_id}")
            return True

        except Exception as e:
            db.session.rollback()
            logger.error(f"更新警報規則失敗: {e}")
            return False

    @staticmethod
    def delete_alert_rule(rule_id):
        """刪除警報規則"""
        try:
            rule = AlertRule.query.get(rule_id)
            if not rule:
                return False

            db.session.delete(rule)
            db.session.commit()

            logger.info(f"警報規則已刪除: {rule_id}")
            return True

        except Exception as e:
            db.session.rollback()
            logger.error(f"刪除警報規則失敗: {e}")
            return False

    @staticmethod
    def get_alerts(alert_type=None, severity=None, status=None, 
                  start_time=None, end_time=None, limit=100):
        """獲取警報列表"""
        try:
            query = Alert.query

            if alert_type:
                query = query.filter_by(alert_type=alert_type)
            if severity:
                query = query.filter_by(severity=severity)
            if status:
                query = query.filter_by(status=status)
            if start_time:
                query = query.filter(Alert.triggered_at >= start_time)
            if end_time:
                query = query.filter(Alert.triggered_at <= end_time)

            alerts = query.order_by(desc(Alert.triggered_at)).limit(limit).all()
            return [alert.to_dict() for alert in alerts]

        except Exception as e:
            logger.error(f"獲取警報列表失敗: {e}")
            return []

    @staticmethod
    def update_alert_status(alert_id, status, user_id=None):
        """更新警報狀態"""
        try:
            alert = Alert.query.get(alert_id)
            if not alert:
                return False

            if status == 'acknowledged':
                alert.acknowledge(user_id)
            elif status == 'resolved':
                alert.resolve(user_id)
            elif status == 'dismissed':
                alert.dismiss(user_id)
            else:
                alert.status = status

            db.session.commit()
            logger.info(f"警報狀態已更新: {alert_id} -> {status}")
            return True

        except Exception as e:
            db.session.rollback()
            logger.error(f"更新警報狀態失敗: {e}")
            return False

    @staticmethod
    def _check_alert_rules(exception_log):
        """檢查是否需要觸發警報"""
        try:
            # 獲取活躍的警報規則
            rules = AlertRule.query.filter_by(is_active=True, is_enabled=True).all()

            for rule in rules:
                if ExceptionService._evaluate_rule(rule, exception_log):
                    ExceptionService._trigger_alert(rule, exception_log)

        except Exception as e:
            logger.error(f"檢查警報規則失敗: {e}")

    @staticmethod
    def _evaluate_rule(rule, exception_log):
        """評估警報規則"""
        try:
            if rule.condition_type == 'exception_count':
                # 檢查指定時間窗口內的異常數量
                end_time = datetime.utcnow()
                start_time = end_time - timedelta(minutes=rule.time_window_minutes)

                count = ExceptionLog.query.filter(
                    and_(
                        ExceptionLog.occurred_at >= start_time,
                        ExceptionLog.occurred_at <= end_time
                    )
                ).count()

                if rule.condition_operator == 'greater_than':
                    return count > int(rule.condition_value)
                elif rule.condition_operator == 'equals':
                    return count == int(rule.condition_value)

            elif rule.condition_type == 'error_rate':
                # 檢查錯誤率（需要與指標服務集成）
                pass

            elif rule.condition_type == 'response_time':
                # 檢查響應時間（需要與指標服務集成）
                pass

            elif rule.condition_type == 'system_performance':
                # 檢查系統性能（需要與指標服務集成）
                pass

            return False

        except Exception as e:
            logger.error(f"評估警報規則失敗: {e}")
            return False

    @staticmethod
    def _trigger_alert(rule, exception_log):
        """觸發警報"""
        try:
            # 創建警報
            alert = Alert(
                alert_type='exception',
                title=f"異常警報: {rule.name}",
                message=ExceptionService._format_alert_message(rule, exception_log),
                severity='error' if exception_log.severity in ['high', 'critical'] else 'warning',
                rule_id=rule.id,
                exception_id=exception_log.id
            )

            db.session.add(alert)
            db.session.commit()

            # 發送通知
            ExceptionService._send_alert_notifications(alert, rule)

            logger.info(f"警報已觸發: {alert.title}")

        except Exception as e:
            db.session.rollback()
            logger.error(f"觸發警報失敗: {e}")

    @staticmethod
    def _format_alert_message(rule, exception_log):
        """格式化警報消息"""
        if rule.alert_message_template:
            return rule.alert_message_template.format(
                exception_type=exception_log.exception_type,
                exception_message=exception_log.exception_message,
                severity=exception_log.severity,
                occurred_at=exception_log.occurred_at.strftime('%Y-%m-%d %H:%M:%S')
            )
        else:
            return f"檢測到異常: {exception_log.exception_type} - {exception_log.exception_message}"

    @staticmethod
    def _send_alert_notifications(alert, rule):
        """發送警報通知"""
        try:
            if not rule.alert_channels:
                return

            # 發送系統通知給管理員
            if 'system' in rule.alert_channels:
                NotificationService.create_notification(
                    user_id=None,  # 發送給所有管理員
                    title=alert.title,
                    message=alert.message,
                    notification_type='error',
                    priority='high' if alert.severity in ['error', 'critical'] else 'normal'
                )

            # 這裡可以添加其他通知渠道：email, SMS, webhook等
            logger.info(f"警報通知已發送: {alert.title}")

        except Exception as e:
            logger.error(f"發送警報通知失敗: {e}")

    @staticmethod
    def start_exception_monitoring():
        """啟動異常監控"""
        def monitoring_loop():
            while True:
                try:
                    # 檢查是否有需要處理的異常
                    ExceptionService._process_pending_exceptions()
                    time.sleep(60)  # 每分鐘檢查一次
                except Exception as e:
                    logger.error(f"異常監控錯誤: {e}")
                    time.sleep(60)

        # 啟動監控線程
        monitoring_thread = threading.Thread(target=monitoring_loop, daemon=True)
        monitoring_thread.start()
        logger.info("異常監控已啟動")

    @staticmethod
    def _process_pending_exceptions():
        """處理待處理的異常"""
        try:
            # 檢查是否有新的嚴重異常需要立即處理
            critical_exceptions = ExceptionLog.query.filter(
                and_(
                    ExceptionLog.severity == 'critical',
                    ExceptionLog.status == 'new'
                )
            ).all()

            for exc in critical_exceptions:
                # 立即發送緊急通知
                NotificationService.create_notification(
                    user_id=None,
                    title=f"緊急異常: {exc.exception_type}",
                    message=f"檢測到嚴重異常: {exc.exception_message}",
                    notification_type='error',
                    priority='urgent'
                )

                # 標記為調查中
                exc.status = 'investigating'
                db.session.commit()

        except Exception as e:
            logger.error(f"處理待處理異常失敗: {e}") 