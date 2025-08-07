import time
import psutil
import threading
from datetime import datetime, timedelta
from sqlalchemy import func, desc, and_
from models.metric_model import Metric, MetricAggregation
from models.base import db
from utils.logger import logger


class MetricService:
    """指標服務"""

    @staticmethod
    def record_metric(metric_type, metric_name, metric_value, metric_unit=None, 
                     user_id=None, task_id=None, order_id=None, printer_id=None,
                     metadata=None, tags=None):
        """記錄指標"""
        try:
            metric = Metric(
                metric_type=metric_type,
                metric_name=metric_name,
                metric_value=metric_value,
                metric_unit=metric_unit,
                user_id=user_id,
                task_id=task_id,
                order_id=order_id,
                printer_id=printer_id,
                metric_data=metadata,
                tags=tags
            )

            db.session.add(metric)
            db.session.commit()

            logger.debug(f"指標記錄成功: {metric_name} = {metric_value}")

        except Exception as e:
            db.session.rollback()
            logger.error(f"記錄指標失敗: {e}")

    @staticmethod
    def record_api_request(endpoint, method, response_time, status_code, user_id=None):
        """記錄API請求指標"""
        MetricService.record_metric(
            metric_type='api_request',
            metric_name=f'{method}_{endpoint}',
            metric_value=response_time,
            metric_unit='ms',
            user_id=user_id,
            metadata={
                'endpoint': endpoint,
                'method': method,
                'status_code': status_code
            },
            tags=['api', 'request']
        )

    @staticmethod
    def record_task_processing(task_id, stage, duration, success=True, error_message=None):
        """記錄任務處理指標"""
        MetricService.record_metric(
            metric_type='task_processing',
            metric_name=f'task_{stage}',
            metric_value=duration,
            metric_unit='ms',
            task_id=task_id,
            metadata={
                'stage': stage,
                'success': success,
                'error_message': error_message
            },
            tags=['task', 'processing']
        )

    @staticmethod
    def record_user_activity(user_id, activity_type, metadata=None):
        """記錄用戶活動指標"""
        MetricService.record_metric(
            metric_type='user_activity',
            metric_name=activity_type,
            metric_value=1,
            metric_unit='count',
            user_id=user_id,
            metadata=metadata,
            tags=['user', 'activity']
        )

    @staticmethod
    def record_system_performance():
        """記錄系統性能指標"""
        try:
            # CPU使用率
            cpu_percent = psutil.cpu_percent(interval=1)
            MetricService.record_metric(
                metric_type='system_performance',
                metric_name='cpu_usage',
                metric_value=cpu_percent,
                metric_unit='%',
                tags=['system', 'performance', 'cpu']
            )

            # 內存使用率
            memory = psutil.virtual_memory()
            MetricService.record_metric(
                metric_type='system_performance',
                metric_name='memory_usage',
                metric_value=memory.percent,
                metric_unit='%',
                tags=['system', 'performance', 'memory']
            )

            # 磁盤使用率
            disk = psutil.disk_usage('/')
            disk_percent = (disk.used / disk.total) * 100
            MetricService.record_metric(
                metric_type='system_performance',
                metric_name='disk_usage',
                metric_value=disk_percent,
                metric_unit='%',
                tags=['system', 'performance', 'disk']
            )

        except Exception as e:
            logger.error(f"記錄系統性能指標失敗: {e}")

    @staticmethod
    def record_error_rate(error_type, error_count, total_count):
        """記錄錯誤率"""
        error_rate = (error_count / total_count * 100) if total_count > 0 else 0
        MetricService.record_metric(
            metric_type='error_rate',
            metric_name=f'{error_type}_error_rate',
            metric_value=error_rate,
            metric_unit='%',
            metadata={
                'error_count': error_count,
                'total_count': total_count
            },
            tags=['error', 'rate']
        )

    @staticmethod
    def get_metrics(metric_type=None, metric_name=None, user_id=None, 
                   start_time=None, end_time=None, limit=100):
        """獲取指標數據"""
        try:
            query = Metric.query

            if metric_type:
                query = query.filter_by(metric_type=metric_type)
            if metric_name:
                query = query.filter_by(metric_name=metric_name)
            if user_id:
                query = query.filter_by(user_id=user_id)
            if start_time:
                query = query.filter(Metric.timestamp >= start_time)
            if end_time:
                query = query.filter(Metric.timestamp <= end_time)

            metrics = query.order_by(desc(Metric.timestamp)).limit(limit).all()
            return [metric.to_dict() for metric in metrics]

        except Exception as e:
            logger.error(f"獲取指標數據失敗: {e}")
            return []

    @staticmethod
    def get_aggregated_metrics(metric_type, metric_name, aggregation_type, 
                             time_bucket, start_time, end_time, tags=None):
        """獲取聚合指標數據"""
        try:
            query = MetricAggregation.query.filter(
                and_(
                    MetricAggregation.metric_type == metric_type,
                    MetricAggregation.metric_name == metric_name,
                    MetricAggregation.aggregation_type == aggregation_type,
                    MetricAggregation.time_bucket == time_bucket,
                    MetricAggregation.start_time >= start_time,
                    MetricAggregation.end_time <= end_time
                )
            )

            if tags:
                # 簡單的標籤過濾，實際應用中可能需要更複雜的查詢
                pass

            aggregations = query.order_by(MetricAggregation.start_time).all()
            return [agg.to_dict() for agg in aggregations]

        except Exception as e:
            logger.error(f"獲取聚合指標數據失敗: {e}")
            return []

    @staticmethod
    def calculate_aggregations(time_bucket='1h'):
        """計算指標聚合"""
        try:
            now = datetime.utcnow()
            
            # 根據時間桶計算時間範圍
            if time_bucket == '1m':
                start_time = now - timedelta(minutes=1)
            elif time_bucket == '5m':
                start_time = now - timedelta(minutes=5)
            elif time_bucket == '1h':
                start_time = now - timedelta(hours=1)
            elif time_bucket == '1d':
                start_time = now - timedelta(days=1)
            else:
                start_time = now - timedelta(hours=1)

            # 獲取需要聚合的指標
            metrics = Metric.query.filter(
                and_(
                    Metric.timestamp >= start_time,
                    Metric.timestamp <= now
                )
            ).all()

            # 按指標名稱分組
            metric_groups = {}
            for metric in metrics:
                key = (metric.metric_type, metric.metric_name)
                if key not in metric_groups:
                    metric_groups[key] = []
                metric_groups[key].append(metric)

            # 計算聚合值
            for (metric_type, metric_name), metric_list in metric_groups.items():
                values = [m.metric_value for m in metric_list]
                
                # 計算各種聚合
                aggregations = [
                    ('min', min(values)),
                    ('max', max(values)),
                    ('avg', sum(values) / len(values)),
                    ('sum', sum(values)),
                    ('count', len(values))
                ]

                for agg_type, agg_value in aggregations:
                    # 檢查是否已存在聚合記錄
                    existing = MetricAggregation.query.filter(
                        and_(
                            MetricAggregation.metric_type == metric_type,
                            MetricAggregation.metric_name == metric_name,
                            MetricAggregation.aggregation_type == agg_type,
                            MetricAggregation.time_bucket == time_bucket,
                            MetricAggregation.start_time == start_time,
                            MetricAggregation.end_time == now
                        )
                    ).first()

                    if existing:
                        # 更新現有記錄
                        existing.aggregated_value = agg_value
                        existing.count = len(values)
                        existing.updated_at = now
                    else:
                        # 創建新記錄
                        aggregation = MetricAggregation(
                            metric_type=metric_type,
                            metric_name=metric_name,
                            aggregation_type=agg_type,
                            aggregated_value=agg_value,
                            count=len(values),
                            time_bucket=time_bucket,
                            start_time=start_time,
                            end_time=now
                        )
                        db.session.add(aggregation)

            db.session.commit()
            logger.info(f"指標聚合計算完成: {len(metric_groups)} 個指標組")

        except Exception as e:
            db.session.rollback()
            logger.error(f"計算指標聚合失敗: {e}")

    @staticmethod
    def get_performance_summary(hours=24):
        """獲取性能摘要"""
        try:
            end_time = datetime.utcnow()
            start_time = end_time - timedelta(hours=hours)

            # API響應時間統計
            api_metrics = Metric.query.filter(
                and_(
                    Metric.metric_type == 'api_request',
                    Metric.timestamp >= start_time,
                    Metric.timestamp <= end_time
                )
            ).all()

            api_response_times = [m.metric_value for m in api_metrics]
            avg_response_time = sum(api_response_times) / len(api_response_times) if api_response_times else 0

            # 錯誤率統計
            error_metrics = Metric.query.filter(
                and_(
                    Metric.metric_type == 'error_rate',
                    Metric.timestamp >= start_time,
                    Metric.timestamp <= end_time
                )
            ).all()

            avg_error_rate = sum(m.metric_value for m in error_metrics) / len(error_metrics) if error_metrics else 0

            # 系統性能統計
            system_metrics = Metric.query.filter(
                and_(
                    Metric.metric_type == 'system_performance',
                    Metric.timestamp >= start_time,
                    Metric.timestamp <= end_time
                )
            ).all()

            cpu_usage = [m.metric_value for m in system_metrics if m.metric_name == 'cpu_usage']
            memory_usage = [m.metric_value for m in system_metrics if m.metric_name == 'memory_usage']

            avg_cpu_usage = sum(cpu_usage) / len(cpu_usage) if cpu_usage else 0
            avg_memory_usage = sum(memory_usage) / len(memory_usage) if memory_usage else 0

            return {
                'period_hours': hours,
                'api_performance': {
                    'avg_response_time': round(avg_response_time, 2),
                    'total_requests': len(api_response_times)
                },
                'error_rate': {
                    'avg_error_rate': round(avg_error_rate, 2)
                },
                'system_performance': {
                    'avg_cpu_usage': round(avg_cpu_usage, 2),
                    'avg_memory_usage': round(avg_memory_usage, 2)
                }
            }

        except Exception as e:
            logger.error(f"獲取性能摘要失敗: {e}")
            return None

    @staticmethod
    def start_performance_monitoring():
        """啟動性能監控"""
        def monitor_loop():
            while True:
                try:
                    MetricService.record_system_performance()
                    time.sleep(60)  # 每分鐘記錄一次
                except Exception as e:
                    logger.error(f"性能監控錯誤: {e}")
                    time.sleep(60)

        # 啟動監控線程
        monitor_thread = threading.Thread(target=monitor_loop, daemon=True)
        monitor_thread.start()
        logger.info("性能監控已啟動")

    @staticmethod
    def start_aggregation_scheduler():
        """啟動聚合調度器"""
        def aggregation_loop():
            while True:
                try:
                    # 計算不同時間桶的聚合
                    MetricService.calculate_aggregations('1m')
                    MetricService.calculate_aggregations('5m')
                    MetricService.calculate_aggregations('1h')
                    MetricService.calculate_aggregations('1d')
                    time.sleep(300)  # 每5分鐘執行一次
                except Exception as e:
                    logger.error(f"聚合調度器錯誤: {e}")
                    time.sleep(300)

        # 啟動聚合線程
        aggregation_thread = threading.Thread(target=aggregation_loop, daemon=True)
        aggregation_thread.start()
        logger.info("指標聚合調度器已啟動") 