import time
import threading
import json
import os
from typing import Dict, List, Optional, Callable
from datetime import datetime, timedelta
from dataclasses import dataclass, asdict
from enum import Enum
import logging


class TaskPriority(Enum):
    """任務優先級"""
    LOW = 1
    NORMAL = 2
    HIGH = 3
    URGENT = 4
    CRITICAL = 5


class TaskStatus(Enum):
    """任務狀態"""
    PENDING = "pending"
    RUNNING = "running"
    COMPLETED = "completed"
    FAILED = "failed"
    TIMEOUT = "timeout"
    CANCELLED = "cancelled"


@dataclass
class SLARule:
    """SLA規則"""
    name: str
    max_duration: float  # 最大執行時間（秒）
    retry_count: int = 3
    retry_delay: float = 5.0  # 重試延遲（秒）
    priority: TaskPriority = TaskPriority.NORMAL
    timeout_action: str = "retry"  # retry, fail, escalate
    escalation_threshold: int = 2  # 升級閾值


@dataclass
class TaskMetrics:
    """任務指標"""
    task_id: str
    start_time: datetime
    end_time: Optional[datetime] = None
    duration: Optional[float] = None
    retry_count: int = 0
    status: TaskStatus = TaskStatus.PENDING
    sla_breach: bool = False
    sla_breach_duration: Optional[float] = None
    error_message: Optional[str] = None
    performance_score: Optional[float] = None


class SLAManager:
    """SLA管理器"""
    
    def __init__(self, config_path: str = "config/sla_config.json"):
        self.config_path = config_path
        self.sla_rules = self._load_sla_rules()
        self.active_tasks = {}  # task_id -> TaskMetrics
        self.task_history = []
        self.monitoring_thread = None
        self.is_monitoring = False
        self.alert_callbacks = []
        
        # 統計數據
        self.stats = {
            'total_tasks': 0,
            'completed_tasks': 0,
            'failed_tasks': 0,
            'timeout_tasks': 0,
            'sla_breaches': 0,
            'average_duration': 0.0,
            'success_rate': 0.0
        }
        
        # 啟動監控
        self.start_monitoring()
    
    def _load_sla_rules(self) -> Dict[str, SLARule]:
        """加載SLA規則"""
        default_rules = {
            'ai_processing': SLARule(
                name='AI模型生成',
                max_duration=300.0,  # 5分鐘
                retry_count=3,
                retry_delay=10.0,
                priority=TaskPriority.HIGH,
                timeout_action='retry'
            ),
            'file_conversion': SLARule(
                name='文件格式轉換',
                max_duration=60.0,  # 1分鐘
                retry_count=2,
                retry_delay=5.0,
                priority=TaskPriority.NORMAL,
                timeout_action='retry'
            ),
            'print_preparation': SLARule(
                name='打印準備',
                max_duration=120.0,  # 2分鐘
                retry_count=2,
                retry_delay=5.0,
                priority=TaskPriority.NORMAL,
                timeout_action='retry'
            ),
            'urgent_processing': SLARule(
                name='緊急處理',
                max_duration=180.0,  # 3分鐘
                retry_count=1,
                retry_delay=5.0,
                priority=TaskPriority.URGENT,
                timeout_action='escalate'
            )
        }
        
        # 嘗試從配置文件加載
        try:
            if os.path.exists(self.config_path):
                with open(self.config_path, 'r', encoding='utf-8') as f:
                    config_data = json.load(f)
                
                rules = {}
                for rule_name, rule_data in config_data.items():
                    rules[rule_name] = SLARule(
                        name=rule_data['name'],
                        max_duration=rule_data['max_duration'],
                        retry_count=rule_data.get('retry_count', 3),
                        retry_delay=rule_data.get('retry_delay', 5.0),
                        priority=TaskPriority(rule_data.get('priority', 2)),
                        timeout_action=rule_data.get('timeout_action', 'retry'),
                        escalation_threshold=rule_data.get('escalation_threshold', 2)
                    )
                return rules
        except Exception as e:
            logging.warning(f"無法加載SLA配置文件，使用默認規則: {e}")
        
        return default_rules
    
    def register_task(self, task_id: str, task_type: str, priority: TaskPriority = None) -> Dict:
        """註冊任務"""
        if task_id in self.active_tasks:
            return {'error': f'任務 {task_id} 已存在'}
        
        # 獲取SLA規則
        sla_rule = self.sla_rules.get(task_type)
        if not sla_rule:
            return {'error': f'未知的任務類型: {task_type}'}
        
        # 創建任務指標
        task_metrics = TaskMetrics(
            task_id=task_id,
            start_time=datetime.now(),
            status=TaskStatus.PENDING
        )
        
        self.active_tasks[task_id] = task_metrics
        self.stats['total_tasks'] += 1
        
        return {
            'success': True,
            'task_id': task_id,
            'sla_rule': asdict(sla_rule),
            'estimated_duration': sla_rule.max_duration
        }
    
    def start_task(self, task_id: str) -> Dict:
        """開始任務"""
        if task_id not in self.active_tasks:
            return {'error': f'任務 {task_id} 不存在'}
        
        task_metrics = self.active_tasks[task_id]
        task_metrics.status = TaskStatus.RUNNING
        task_metrics.start_time = datetime.now()
        
        return {'success': True, 'start_time': task_metrics.start_time.isoformat()}
    
    def complete_task(self, task_id: str, success: bool = True, error_message: str = None) -> Dict:
        """完成任務"""
        if task_id not in self.active_tasks:
            return {'error': f'任務 {task_id} 不存在'}
        
        task_metrics = self.active_tasks[task_id]
        task_metrics.end_time = datetime.now()
        task_metrics.duration = (task_metrics.end_time - task_metrics.start_time).total_seconds()
        
        if success:
            task_metrics.status = TaskStatus.COMPLETED
            self.stats['completed_tasks'] += 1
        else:
            task_metrics.status = TaskStatus.FAILED
            task_metrics.error_message = error_message
            self.stats['failed_tasks'] += 1
        
        # 檢查SLA違規
        self._check_sla_compliance(task_metrics)
        
        # 計算性能分數
        task_metrics.performance_score = self._calculate_performance_score(task_metrics)
        
        # 移動到歷史記錄
        self.task_history.append(task_metrics)
        del self.active_tasks[task_id]
        
        # 更新統計
        self._update_stats()
        
        return {
            'success': True,
            'duration': task_metrics.duration,
            'status': task_metrics.status.value,
            'sla_breach': task_metrics.sla_breach,
            'performance_score': task_metrics.performance_score
        }
    
    def timeout_task(self, task_id: str) -> Dict:
        """任務超時處理"""
        if task_id not in self.active_tasks:
            return {'error': f'任務 {task_id} 不存在'}
        
        task_metrics = self.active_tasks[task_id]
        task_metrics.status = TaskStatus.TIMEOUT
        task_metrics.end_time = datetime.now()
        task_metrics.duration = (task_metrics.end_time - task_metrics.start_time).total_seconds()
        task_metrics.sla_breach = True
        task_metrics.sla_breach_duration = task_metrics.duration
        
        self.stats['timeout_tasks'] += 1
        self.stats['sla_breaches'] += 1
        
        # 觸發超時警報
        self._trigger_timeout_alert(task_metrics)
        
        return {
            'success': True,
            'timeout_duration': task_metrics.duration,
            'sla_breach': True
        }
    
    def retry_task(self, task_id: str) -> Dict:
        """重試任務"""
        if task_id not in self.active_tasks:
            return {'error': f'任務 {task_id} 不存在'}
        
        task_metrics = self.active_tasks[task_id]
        task_metrics.retry_count += 1
        task_metrics.start_time = datetime.now()
        task_metrics.status = TaskStatus.RUNNING
        
        return {
            'success': True,
            'retry_count': task_metrics.retry_count,
            'retry_time': task_metrics.start_time.isoformat()
        }
    
    def _check_sla_compliance(self, task_metrics: TaskMetrics):
        """檢查SLA合規性"""
        if task_metrics.duration is None:
            return
        
        # 這裡需要根據任務類型獲取對應的SLA規則
        # 簡化處理，假設所有任務使用相同的SLA規則
        sla_rule = list(self.sla_rules.values())[0]
        
        if task_metrics.duration > sla_rule.max_duration:
            task_metrics.sla_breach = True
            task_metrics.sla_breach_duration = task_metrics.duration - sla_rule.max_duration
            self.stats['sla_breaches'] += 1
    
    def _calculate_performance_score(self, task_metrics: TaskMetrics) -> float:
        """計算性能分數"""
        if task_metrics.duration is None:
            return 0.0
        
        # 簡化的性能分數計算
        base_score = 100.0
        
        # 根據執行時間扣分
        sla_rule = list(self.sla_rules.values())[0]
        time_penalty = min(50, (task_metrics.duration / sla_rule.max_duration) * 50)
        
        # 根據重試次數扣分
        retry_penalty = task_metrics.retry_count * 10
        
        # 根據SLA違規扣分
        sla_penalty = 20 if task_metrics.sla_breach else 0
        
        final_score = max(0, base_score - time_penalty - retry_penalty - sla_penalty)
        return round(final_score, 2)
    
    def _update_stats(self):
        """更新統計數據"""
        if self.stats['total_tasks'] > 0:
            self.stats['success_rate'] = (
                self.stats['completed_tasks'] / self.stats['total_tasks']
            ) * 100
        
        # 計算平均執行時間
        completed_tasks = [t for t in self.task_history if t.duration is not None]
        if completed_tasks:
            self.stats['average_duration'] = sum(t.duration for t in completed_tasks) / len(completed_tasks)
    
    def start_monitoring(self):
        """啟動監控"""
        if self.is_monitoring:
            return
        
        self.is_monitoring = True
        self.monitoring_thread = threading.Thread(target=self._monitor_tasks, daemon=True)
        self.monitoring_thread.start()
    
    def stop_monitoring(self):
        """停止監控"""
        self.is_monitoring = False
        if self.monitoring_thread:
            self.monitoring_thread.join()
    
    def _monitor_tasks(self):
        """監控任務"""
        while self.is_monitoring:
            current_time = datetime.now()
            
            for task_id, task_metrics in list(self.active_tasks.items()):
                if task_metrics.status == TaskStatus.RUNNING:
                    # 檢查是否超時
                    sla_rule = list(self.sla_rules.values())[0]  # 簡化處理
                    elapsed_time = (current_time - task_metrics.start_time).total_seconds()
                    
                    if elapsed_time > sla_rule.max_duration:
                        self.timeout_task(task_id)
            
            time.sleep(1)  # 每秒檢查一次
    
    def _trigger_timeout_alert(self, task_metrics: TaskMetrics):
        """觸發超時警報"""
        alert_data = {
            'type': 'timeout',
            'task_id': task_metrics.task_id,
            'duration': task_metrics.duration,
            'timestamp': datetime.now().isoformat(),
            'message': f'任務 {task_metrics.task_id} 執行超時，耗時 {task_metrics.duration:.2f} 秒'
        }
        
        # 調用所有註冊的警報回調
        for callback in self.alert_callbacks:
            try:
                callback(alert_data)
            except Exception as e:
                logging.error(f"警報回調執行失敗: {e}")
    
    def add_alert_callback(self, callback: Callable[[Dict], None]):
        """添加警報回調"""
        self.alert_callbacks.append(callback)
    
    def get_task_status(self, task_id: str) -> Dict:
        """獲取任務狀態"""
        if task_id in self.active_tasks:
            task_metrics = self.active_tasks[task_id]
            return {
                'task_id': task_id,
                'status': task_metrics.status.value,
                'start_time': task_metrics.start_time.isoformat(),
                'elapsed_time': (datetime.now() - task_metrics.start_time).total_seconds(),
                'retry_count': task_metrics.retry_count
            }
        
        # 檢查歷史記錄
        for task_metrics in self.task_history:
            if task_metrics.task_id == task_id:
                return {
                    'task_id': task_id,
                    'status': task_metrics.status.value,
                    'start_time': task_metrics.start_time.isoformat(),
                    'end_time': task_metrics.end_time.isoformat() if task_metrics.end_time else None,
                    'duration': task_metrics.duration,
                    'retry_count': task_metrics.retry_count,
                    'sla_breach': task_metrics.sla_breach,
                    'performance_score': task_metrics.performance_score
                }
        
        return {'error': f'任務 {task_id} 不存在'}
    
    def get_sla_stats(self) -> Dict:
        """獲取SLA統計"""
        return {
            'current_stats': self.stats.copy(),
            'active_tasks': len(self.active_tasks),
            'historical_tasks': len(self.task_history),
            'sla_compliance_rate': self._calculate_sla_compliance_rate(),
            'average_performance_score': self._calculate_average_performance_score(),
            'recent_performance': self._get_recent_performance()
        }
    
    def _calculate_sla_compliance_rate(self) -> float:
        """計算SLA合規率"""
        if not self.task_history:
            return 100.0
        
        compliant_tasks = len([t for t in self.task_history if not t.sla_breach])
        return (compliant_tasks / len(self.task_history)) * 100
    
    def _calculate_average_performance_score(self) -> float:
        """計算平均性能分數"""
        tasks_with_score = [t for t in self.task_history if t.performance_score is not None]
        if not tasks_with_score:
            return 0.0
        
        return sum(t.performance_score for t in tasks_with_score) / len(tasks_with_score)
    
    def _get_recent_performance(self, hours: int = 24) -> Dict:
        """獲取最近性能數據"""
        cutoff_time = datetime.now() - timedelta(hours=hours)
        recent_tasks = [t for t in self.task_history if t.start_time > cutoff_time]
        
        if not recent_tasks:
            return {'count': 0, 'success_rate': 0, 'avg_duration': 0}
        
        completed = len([t for t in recent_tasks if t.status == TaskStatus.COMPLETED])
        success_rate = (completed / len(recent_tasks)) * 100
        
        durations = [t.duration for t in recent_tasks if t.duration is not None]
        avg_duration = sum(durations) / len(durations) if durations else 0
        
        return {
            'count': len(recent_tasks),
            'success_rate': success_rate,
            'avg_duration': avg_duration
        }
    
    def export_metrics(self, file_path: str):
        """導出指標數據"""
        export_data = {
            'export_time': datetime.now().isoformat(),
            'stats': self.stats,
            'active_tasks': [asdict(t) for t in self.active_tasks.values()],
            'task_history': [asdict(t) for t in self.task_history]
        }
        
        with open(file_path, 'w', encoding='utf-8') as f:
            json.dump(export_data, f, indent=2, default=str)
    
    def cleanup_old_history(self, days: int = 30):
        """清理舊的歷史記錄"""
        cutoff_time = datetime.now() - timedelta(days=days)
        self.task_history = [t for t in self.task_history if t.start_time > cutoff_time]
