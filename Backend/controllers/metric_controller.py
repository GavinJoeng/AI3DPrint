from flask import Blueprint, request, jsonify
from services.metric_service import MetricService
from middlewares.auth_middleware import require_auth, require_admin, rate_limit, log_request
from utils.logger import logger
from datetime import datetime, timedelta

metric_bp = Blueprint('metric_bp', __name__)

@metric_bp.route('/performance/summary', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def get_performance_summary():
    """獲取性能摘要"""
    try:
        hours = int(request.args.get('hours', 24))
        
        summary = MetricService.get_performance_summary(hours)
        if not summary:
            return jsonify({'error': '無法獲取性能摘要'}), 500
        
        return jsonify(summary), 200
        
    except Exception as e:
        logger.error(f"獲取性能摘要時發生錯誤: {e}")
        return jsonify({'error': 'Server error during performance summary retrieval'}), 500

@metric_bp.route('/metrics', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=100, window_seconds=60)
@log_request
def get_metrics():
    """獲取指標數據"""
    try:
        metric_type = request.args.get('type')
        metric_name = request.args.get('name')
        user_id = request.args.get('user_id')
        start_time = request.args.get('start_time')
        end_time = request.args.get('end_time')
        limit = int(request.args.get('limit', 100))
        
        # 解析時間
        if start_time:
            start_time = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
        if end_time:
            end_time = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        
        metrics = MetricService.get_metrics(
            metric_type=metric_type,
            metric_name=metric_name,
            user_id=user_id,
            start_time=start_time,
            end_time=end_time,
            limit=limit
        )
        
        return jsonify({
            'metrics': metrics,
            'count': len(metrics)
        }), 200
        
    except Exception as e:
        logger.error(f"獲取指標數據時發生錯誤: {e}")
        return jsonify({'error': 'Server error during metrics retrieval'}), 500

@metric_bp.route('/aggregations', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def get_aggregations():
    """獲取聚合指標數據"""
    try:
        metric_type = request.args.get('type')
        metric_name = request.args.get('name')
        aggregation_type = request.args.get('aggregation_type', 'avg')
        time_bucket = request.args.get('time_bucket', '1h')
        start_time = request.args.get('start_time')
        end_time = request.args.get('end_time')
        
        if not metric_type or not metric_name:
            return jsonify({'error': '缺少必要參數: type, name'}), 400
        
        # 解析時間
        if start_time:
            start_time = datetime.fromisoformat(start_time.replace('Z', '+00:00'))
        else:
            start_time = datetime.utcnow() - timedelta(hours=24)
        
        if end_time:
            end_time = datetime.fromisoformat(end_time.replace('Z', '+00:00'))
        else:
            end_time = datetime.utcnow()
        
        aggregations = MetricService.get_aggregated_metrics(
            metric_type=metric_type,
            metric_name=metric_name,
            aggregation_type=aggregation_type,
            time_bucket=time_bucket,
            start_time=start_time,
            end_time=end_time
        )
        
        return jsonify({
            'aggregations': aggregations,
            'count': len(aggregations)
        }), 200
        
    except Exception as e:
        logger.error(f"獲取聚合指標數據時發生錯誤: {e}")
        return jsonify({'error': 'Server error during aggregations retrieval'}), 500

@metric_bp.route('/api/requests', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def get_api_metrics():
    """獲取API請求指標"""
    try:
        hours = int(request.args.get('hours', 24))
        endpoint = request.args.get('endpoint')
        method = request.args.get('method')
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        # 構建查詢條件
        metric_name = None
        if endpoint and method:
            metric_name = f'{method}_{endpoint}'
        elif endpoint:
            # 模糊匹配端點
            pass  # 需要實現模糊查詢
        
        metrics = MetricService.get_metrics(
            metric_type='api_request',
            metric_name=metric_name,
            start_time=start_time,
            end_time=end_time,
            limit=1000
        )
        
        # 按端點分組統計
        endpoint_stats = {}
        for metric in metrics:
            endpoint = metric.get('metadata', {}).get('endpoint', 'unknown')
            method = metric.get('metadata', {}).get('method', 'unknown')
            key = f'{method} {endpoint}'
            
            if key not in endpoint_stats:
                endpoint_stats[key] = {
                    'endpoint': endpoint,
                    'method': method,
                    'count': 0,
                    'total_time': 0,
                    'avg_time': 0,
                    'min_time': float('inf'),
                    'max_time': 0,
                    'error_count': 0
                }
            
            stats = endpoint_stats[key]
            stats['count'] += 1
            stats['total_time'] += metric['metric_value']
            
            if metric['metric_value'] < stats['min_time']:
                stats['min_time'] = metric['metric_value']
            if metric['metric_value'] > stats['max_time']:
                stats['max_time'] = metric['metric_value']
            
            # 檢查錯誤狀態
            status_code = metric.get('metadata', {}).get('status_code', 200)
            if status_code >= 400:
                stats['error_count'] += 1
        
        # 計算平均值
        for stats in endpoint_stats.values():
            if stats['count'] > 0:
                stats['avg_time'] = stats['total_time'] / stats['count']
                stats['error_rate'] = (stats['error_count'] / stats['count']) * 100
            else:
                stats['avg_time'] = 0
                stats['error_rate'] = 0
            
            # 格式化數值
            stats['avg_time'] = round(stats['avg_time'], 2)
            stats['error_rate'] = round(stats['error_rate'], 2)
            stats['min_time'] = round(stats['min_time'], 2) if stats['min_time'] != float('inf') else 0
            stats['max_time'] = round(stats['max_time'], 2)
        
        return jsonify({
            'period_hours': hours,
            'endpoints': list(endpoint_stats.values())
        }), 200
        
    except Exception as e:
        logger.error(f"獲取API指標時發生錯誤: {e}")
        return jsonify({'error': 'Server error during API metrics retrieval'}), 500

@metric_bp.route('/system/performance', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def get_system_performance():
    """獲取系統性能指標"""
    try:
        hours = int(request.args.get('hours', 1))
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        metrics = MetricService.get_metrics(
            metric_type='system_performance',
            start_time=start_time,
            end_time=end_time,
            limit=1000
        )
        
        # 按指標名稱分組
        performance_data = {
            'cpu_usage': [],
            'memory_usage': [],
            'disk_usage': []
        }
        
        for metric in metrics:
            metric_name = metric['metric_name']
            if metric_name in performance_data:
                performance_data[metric_name].append({
                    'timestamp': metric['timestamp'],
                    'value': metric['metric_value']
                })
        
        # 計算統計信息
        stats = {}
        for metric_name, data in performance_data.items():
            if data:
                values = [d['value'] for d in data]
                stats[metric_name] = {
                    'current': round(values[-1], 2) if values else 0,
                    'average': round(sum(values) / len(values), 2),
                    'min': round(min(values), 2),
                    'max': round(max(values), 2),
                    'data_points': len(values)
                }
            else:
                stats[metric_name] = {
                    'current': 0,
                    'average': 0,
                    'min': 0,
                    'max': 0,
                    'data_points': 0
                }
        
        return jsonify({
            'period_hours': hours,
            'stats': stats,
            'raw_data': performance_data
        }), 200
        
    except Exception as e:
        logger.error(f"獲取系統性能指標時發生錯誤: {e}")
        return jsonify({'error': 'Server error during system performance retrieval'}), 500

@metric_bp.route('/tasks/processing', methods=['GET'])
@require_auth
@require_admin
@rate_limit(max_requests=50, window_seconds=60)
@log_request
def get_task_processing_metrics():
    """獲取任務處理指標"""
    try:
        hours = int(request.args.get('hours', 24))
        
        end_time = datetime.utcnow()
        start_time = end_time - timedelta(hours=hours)
        
        metrics = MetricService.get_metrics(
            metric_type='task_processing',
            start_time=start_time,
            end_time=end_time,
            limit=1000
        )
        
        # 按處理階段分組
        stage_stats = {}
        for metric in metrics:
            stage = metric.get('metadata', {}).get('stage', 'unknown')
            success = metric.get('metadata', {}).get('success', True)
            
            if stage not in stage_stats:
                stage_stats[stage] = {
                    'stage': stage,
                    'count': 0,
                    'success_count': 0,
                    'error_count': 0,
                    'total_duration': 0,
                    'avg_duration': 0,
                    'min_duration': float('inf'),
                    'max_duration': 0
                }
            
            stats = stage_stats[stage]
            stats['count'] += 1
            stats['total_duration'] += metric['metric_value']
            
            if metric['metric_value'] < stats['min_duration']:
                stats['min_duration'] = metric['metric_value']
            if metric['metric_value'] > stats['max_duration']:
                stats['max_duration'] = metric['metric_value']
            
            if success:
                stats['success_count'] += 1
            else:
                stats['error_count'] += 1
        
        # 計算統計信息
        for stats in stage_stats.values():
            if stats['count'] > 0:
                stats['avg_duration'] = stats['total_duration'] / stats['count']
                stats['success_rate'] = (stats['success_count'] / stats['count']) * 100
                stats['error_rate'] = (stats['error_count'] / stats['count']) * 100
            else:
                stats['avg_duration'] = 0
                stats['success_rate'] = 0
                stats['error_rate'] = 0
            
            # 格式化數值
            stats['avg_duration'] = round(stats['avg_duration'], 2)
            stats['success_rate'] = round(stats['success_rate'], 2)
            stats['error_rate'] = round(stats['error_rate'], 2)
            stats['min_duration'] = round(stats['min_duration'], 2) if stats['min_duration'] != float('inf') else 0
            stats['max_duration'] = round(stats['max_duration'], 2)
        
        return jsonify({
            'period_hours': hours,
            'stages': list(stage_stats.values())
        }), 200
        
    except Exception as e:
        logger.error(f"獲取任務處理指標時發生錯誤: {e}")
        return jsonify({'error': 'Server error during task processing metrics retrieval'}), 500

@metric_bp.route('/calculate', methods=['POST'])
@require_auth
@require_admin
@rate_limit(max_requests=10, window_seconds=60)
@log_request
def calculate_aggregations():
    """手動觸發指標聚合計算"""
    try:
        data = request.get_json()
        time_bucket = data.get('time_bucket', '1h')
        
        MetricService.calculate_aggregations(time_bucket)
        
        return jsonify({
            'message': f'指標聚合計算完成: {time_bucket}'
        }), 200
        
    except Exception as e:
        logger.error(f"計算指標聚合時發生錯誤: {e}")
        return jsonify({'error': 'Server error during aggregation calculation'}), 500 