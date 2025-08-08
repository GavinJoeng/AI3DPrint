import trimesh
import numpy as np
from typing import Dict, List, Tuple, Optional
import json
import os
import threading
import time
from concurrent.futures import ThreadPoolExecutor


class ProgressivePreview:
    """漸進式預覽系統"""
    
    def __init__(self):
        self.preview_cache = {}  # 緩存預覽模型
        self.loading_tasks = {}  # 正在加載的任務
        self.executor = ThreadPoolExecutor(max_workers=3)
    
    def generate_preview_levels(self, mesh_path: str, task_id: str) -> Dict:
        """生成多級預覽模型"""
        try:
            # 加載原始模型
            original_mesh = trimesh.load(mesh_path)
            
            # 生成不同精度的預覽
            previews = {
                'low': self._generate_low_preview(original_mesh),
                'medium': self._generate_medium_preview(original_mesh),
                'high': self._generate_high_preview(original_mesh)
            }
            
            # 保存預覽文件
            preview_paths = {}
            for level, mesh in previews.items():
                preview_path = self._save_preview_mesh(mesh, task_id, level)
                preview_paths[level] = preview_path
            
            # 計算文件大小
            file_sizes = {}
            for level, path in preview_paths.items():
                file_sizes[level] = os.path.getsize(path)
            
            return {
                'success': True,
                'preview_paths': preview_paths,
                'file_sizes': file_sizes,
                'mesh_info': {
                    'original_vertices': len(original_mesh.vertices),
                    'original_faces': len(original_mesh.faces),
                    'low_vertices': len(previews['low'].vertices),
                    'low_faces': len(previews['low'].faces),
                    'medium_vertices': len(previews['medium'].vertices),
                    'medium_faces': len(previews['medium'].faces),
                    'high_vertices': len(previews['high'].vertices),
                    'high_faces': len(previews['high'].faces)
                }
            }
            
        except Exception as e:
            return {'error': f'生成預覽失敗: {str(e)}'}
    
    def _generate_low_preview(self, mesh: trimesh.Trimesh) -> trimesh.Trimesh:
        """生成低精度預覽 (快速加載)"""
        # 簡化到1000面以下
        target_faces = min(1000, len(mesh.faces))
        simplified = mesh.simplify_quadratic_decimation(target_faces)
        
        # 輕微平滑
        simplified = simplified.smoothed()
        
        return simplified
    
    def _generate_medium_preview(self, mesh: trimesh.Trimesh) -> trimesh.Trimesh:
        """生成中等精度預覽"""
        # 簡化到5000面以下
        target_faces = min(5000, len(mesh.faces))
        simplified = mesh.simplify_quadratic_decimation(target_faces)
        
        return simplified
    
    def _generate_high_preview(self, mesh: trimesh.Trimesh) -> trimesh.Trimesh:
        """生成高精度預覽"""
        # 簡化到20000面以下
        target_faces = min(20000, len(mesh.faces))
        simplified = mesh.simplify_quadratic_decimation(target_faces)
        
        return simplified
    
    def _save_preview_mesh(self, mesh: trimesh.Trimesh, task_id: str, level: str) -> str:
        """保存預覽模型"""
        # 創建預覽目錄
        preview_dir = f'static/previews/{task_id}'
        os.makedirs(preview_dir, exist_ok=True)
        
        # 保存為OBJ格式 (較小的文件大小)
        preview_path = f'{preview_dir}/preview_{level}.obj'
        mesh.export(preview_path)
        
        return preview_path
    
    def get_preview_url(self, task_id: str, level: str = 'low') -> str:
        """獲取預覽URL"""
        return f'/static/previews/{task_id}/preview_{level}.obj'
    
    def start_progressive_loading(self, task_id: str, mesh_path: str) -> Dict:
        """開始漸進式加載"""
        if task_id in self.loading_tasks:
            return {'status': 'already_loading'}
        
        # 標記為正在加載
        self.loading_tasks[task_id] = {
            'status': 'loading',
            'start_time': time.time(),
            'current_level': 'low'
        }
        
        # 異步生成預覽
        future = self.executor.submit(self._generate_previews_async, task_id, mesh_path)
        
        return {
            'status': 'started',
            'task_id': task_id,
            'low_preview_url': self.get_preview_url(task_id, 'low')
        }
    
    def _generate_previews_async(self, task_id: str, mesh_path: str):
        """異步生成預覽"""
        try:
            # 生成低精度預覽 (優先)
            mesh = trimesh.load(mesh_path)
            low_preview = self._generate_low_preview(mesh)
            self._save_preview_mesh(low_preview, task_id, 'low')
            
            # 更新狀態
            self.loading_tasks[task_id]['current_level'] = 'low'
            self.loading_tasks[task_id]['low_ready'] = True
            
            # 生成中等精度預覽
            medium_preview = self._generate_medium_preview(mesh)
            self._save_preview_mesh(medium_preview, task_id, 'medium')
            
            self.loading_tasks[task_id]['current_level'] = 'medium'
            self.loading_tasks[task_id]['medium_ready'] = True
            
            # 生成高精度預覽
            high_preview = self._generate_high_preview(mesh)
            self._save_preview_mesh(high_preview, task_id, 'high')
            
            # 完成加載
            self.loading_tasks[task_id]['status'] = 'completed'
            self.loading_tasks[task_id]['current_level'] = 'high'
            self.loading_tasks[task_id]['high_ready'] = True
            self.loading_tasks[task_id]['end_time'] = time.time()
            
        except Exception as e:
            self.loading_tasks[task_id]['status'] = 'failed'
            self.loading_tasks[task_id]['error'] = str(e)
    
    def get_loading_status(self, task_id: str) -> Dict:
        """獲取加載狀態"""
        if task_id not in self.loading_tasks:
            return {'status': 'not_found'}
        
        task_info = self.loading_tasks[task_id]
        
        # 計算加載進度
        progress = 0
        if task_info['status'] == 'loading':
            if task_info.get('low_ready'):
                progress = 33
            if task_info.get('medium_ready'):
                progress = 66
            if task_info.get('high_ready'):
                progress = 100
        elif task_info['status'] == 'completed':
            progress = 100
        
        return {
            'status': task_info['status'],
            'progress': progress,
            'current_level': task_info.get('current_level', 'none'),
            'available_levels': self._get_available_levels(task_id),
            'loading_time': time.time() - task_info.get('start_time', time.time()) if 'start_time' in task_info else 0
        }
    
    def _get_available_levels(self, task_id: str) -> List[str]:
        """獲取可用的預覽級別"""
        available = []
        preview_dir = f'static/previews/{task_id}'
        
        for level in ['low', 'medium', 'high']:
            if os.path.exists(f'{preview_dir}/preview_{level}.obj'):
                available.append(level)
        
        return available
    
    def get_optimal_preview_level(self, task_id: str, target_load_time: float = 2.0) -> str:
        """根據目標加載時間選擇最佳預覽級別"""
        available_levels = self._get_available_levels(task_id)
        
        if not available_levels:
            return 'none'
        
        # 根據文件大小估算加載時間
        preview_dir = f'static/previews/{task_id}'
        level_sizes = {}
        
        for level in available_levels:
            file_path = f'{preview_dir}/preview_{level}.obj'
            if os.path.exists(file_path):
                level_sizes[level] = os.path.getsize(file_path)
        
        # 估算加載時間 (假設網絡速度為1MB/s)
        estimated_times = {}
        for level, size in level_sizes.items():
            estimated_times[level] = size / (1024 * 1024)  # 轉換為秒
        
        # 選擇最接近目標時間的級別
        best_level = 'low'
        best_diff = abs(estimated_times.get('low', 0) - target_load_time)
        
        for level, time_est in estimated_times.items():
            diff = abs(time_est - target_load_time)
            if diff < best_diff:
                best_diff = diff
                best_level = level
        
        return best_level
    
    def cleanup_previews(self, task_id: str):
        """清理預覽文件"""
        preview_dir = f'static/previews/{task_id}'
        if os.path.exists(preview_dir):
            import shutil
            shutil.rmtree(preview_dir)
        
        # 清理內存緩存
        if task_id in self.loading_tasks:
            del self.loading_tasks[task_id]
    
    def get_preview_metadata(self, task_id: str) -> Dict:
        """獲取預覽元數據"""
        preview_dir = f'static/previews/{task_id}'
        metadata = {
            'task_id': task_id,
            'available_levels': [],
            'file_sizes': {},
            'mesh_info': {}
        }
        
        if not os.path.exists(preview_dir):
            return metadata
        
        for level in ['low', 'medium', 'high']:
            file_path = f'{preview_dir}/preview_{level}.obj'
            if os.path.exists(file_path):
                metadata['available_levels'].append(level)
                metadata['file_sizes'][level] = os.path.getsize(file_path)
                
                # 加載網格信息
                try:
                    mesh = trimesh.load(file_path)
                    metadata['mesh_info'][level] = {
                        'vertices': len(mesh.vertices),
                        'faces': len(mesh.faces),
                        'volume': float(mesh.volume),
                        'surface_area': float(mesh.area)
                    }
                except:
                    pass
        
        return metadata


class PreviewOptimizer:
    """預覽優化器"""
    
    def __init__(self):
        self.quality_presets = {
            'mobile': {
                'max_faces': 500,
                'max_vertices': 1000,
                'smoothing': True,
                'texture_quality': 'low'
            },
            'tablet': {
                'max_faces': 2000,
                'max_vertices': 4000,
                'smoothing': True,
                'texture_quality': 'medium'
            },
            'desktop': {
                'max_faces': 10000,
                'max_vertices': 20000,
                'smoothing': False,
                'texture_quality': 'high'
            }
        }
    
    def optimize_for_device(self, mesh: trimesh.Trimesh, device_type: str = 'desktop') -> trimesh.Trimesh:
        """根據設備類型優化模型"""
        preset = self.quality_presets.get(device_type, self.quality_presets['desktop'])
        
        # 簡化模型
        target_faces = min(preset['max_faces'], len(mesh.faces))
        optimized = mesh.simplify_quadratic_decimation(target_faces)
        
        # 應用平滑
        if preset['smoothing']:
            optimized = optimized.smoothed()
        
        return optimized
    
    def create_adaptive_preview(self, mesh: trimesh.Trimesh, target_size_mb: float = 1.0) -> trimesh.Trimesh:
        """創建自適應預覽 (目標文件大小)"""
        # 估算當前文件大小
        current_size = len(mesh.vertices) * 12 + len(mesh.faces) * 12  # 粗略估算
        
        # 如果已經小於目標大小，直接返回
        if current_size <= target_size_mb * 1024 * 1024:
            return mesh
        
        # 計算需要簡化的比例
        target_ratio = (target_size_mb * 1024 * 1024) / current_size
        target_faces = int(len(mesh.faces) * target_ratio)
        
        # 簡化模型
        simplified = mesh.simplify_quadratic_decimation(max(100, target_faces))
        
        return simplified
