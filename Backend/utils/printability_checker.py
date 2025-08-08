import trimesh
import numpy as np
from typing import Dict, List, Tuple, Optional
import json
import os


class PrintabilityChecker:
    """3D模型可打印性檢查與自動修復"""
    
    def __init__(self):
        self.min_wall_thickness = 1.0  # 最小壁厚 (mm)
        self.max_overhang_angle = 45   # 最大懸垂角度 (度)
        self.min_base_height = 2.0     # 最小底座高度 (mm)
    
    def check_printability(self, mesh_path: str) -> Dict:
        """檢查3D模型的可打印性"""
        try:
            mesh = trimesh.load(mesh_path)
            return self._analyze_mesh(mesh)
        except Exception as e:
            return {"error": f"無法加載模型: {str(e)}"}
    
    def _analyze_mesh(self, mesh: trimesh.Trimesh) -> Dict:
        """分析網格模型"""
        # 基本檢查
        basic_checks = self._basic_mesh_checks(mesh)
        
        # 幾何檢查
        geometry_checks = self._geometry_checks(mesh)
        
        # 打印性檢查
        printability_checks = self._printability_checks(mesh)
        
        # 計算總體評分
        total_score = self._calculate_printability_score(basic_checks, geometry_checks, printability_checks)
        
        return {
            "total_score": total_score,
            "printability_level": self._get_printability_level(total_score),
            "basic_checks": basic_checks,
            "geometry_checks": geometry_checks,
            "printability_checks": printability_checks,
            "mesh_info": self._get_mesh_info(mesh),
            "fixes_needed": self._identify_fixes_needed(basic_checks, geometry_checks, printability_checks)
        }
    
    def _basic_mesh_checks(self, mesh: trimesh.Trimesh) -> Dict:
        """基本網格檢查"""
        return {
            "is_watertight": mesh.is_watertight,
            "is_winding_consistent": mesh.is_winding_consistent,
            "is_volume_positive": mesh.volume > 0,
            "has_faces": len(mesh.faces) > 0,
            "has_vertices": len(mesh.vertices) > 0,
            "face_count": len(mesh.faces),
            "vertex_count": len(mesh.vertices),
            "volume": float(mesh.volume),
            "surface_area": float(mesh.area)
        }
    
    def _geometry_checks(self, mesh: trimesh.Trimesh) -> Dict:
        """幾何檢查"""
        # 檢查非流形邊
        non_manifold_edges = mesh.edges_unique[mesh.nonmanifold_edges]
        non_manifold_edge_count = len(non_manifold_edges)
        
        # 檢查自交
        self_intersections = mesh.intersections
        self_intersection_count = len(self_intersections)
        
        # 檢查法線一致性
        face_normals = mesh.face_normals
        normal_consistency = self._check_normal_consistency(face_normals)
        
        # 檢查邊界
        boundary_edges = mesh.edges_unique[mesh.boundary_edges]
        boundary_edge_count = len(boundary_edges)
        
        return {
            "non_manifold_edges": non_manifold_edge_count,
            "self_intersections": self_intersection_count,
            "normal_consistency": normal_consistency,
            "boundary_edges": boundary_edge_count,
            "is_manifold": mesh.is_manifold,
            "is_volume_positive": mesh.volume > 0
        }
    
    def _printability_checks(self, mesh: trimesh.Trimesh) -> Dict:
        """打印性檢查"""
        # 檢查薄壁
        wall_thickness = self._check_wall_thickness(mesh)
        
        # 檢查懸垂
        overhang_analysis = self._check_overhangs(mesh)
        
        # 檢查底座穩定性
        base_stability = self._check_base_stability(mesh)
        
        # 檢查尺寸
        dimensions = self._get_dimensions(mesh)
        
        return {
            "wall_thickness": wall_thickness,
            "overhangs": overhang_analysis,
            "base_stability": base_stability,
            "dimensions": dimensions,
            "print_volume": float(mesh.bounding_box.volume)
        }
    
    def _check_wall_thickness(self, mesh: trimesh.Trimesh) -> Dict:
        """檢查壁厚"""
        # 簡化的壁厚檢查 - 使用邊緣長度作為近似
        edge_lengths = mesh.edges_unique_length
        thin_walls = edge_lengths[edge_lengths < self.min_wall_thickness]
        
        return {
            "min_thickness": float(np.min(edge_lengths)) if len(edge_lengths) > 0 else 0,
            "max_thickness": float(np.max(edge_lengths)) if len(edge_lengths) > 0 else 0,
            "avg_thickness": float(np.mean(edge_lengths)) if len(edge_lengths) > 0 else 0,
            "thin_wall_count": len(thin_walls),
            "thin_wall_ratio": len(thin_walls) / len(edge_lengths) if len(edge_lengths) > 0 else 0
        }
    
    def _check_overhangs(self, mesh: trimesh.Trimesh) -> Dict:
        """檢查懸垂"""
        # 獲取面法線
        face_normals = mesh.face_normals
        
        # 計算與垂直方向的夾角
        vertical = np.array([0, 0, 1])
        angles = np.arccos(np.abs(np.dot(face_normals, vertical)))
        angles_degrees = np.degrees(angles)
        
        # 統計懸垂面
        overhang_faces = angles_degrees > self.max_overhang_angle
        overhang_ratio = np.sum(overhang_faces) / len(overhang_faces)
        
        return {
            "max_overhang_angle": float(np.max(angles_degrees)),
            "avg_overhang_angle": float(np.mean(angles_degrees)),
            "overhang_face_count": int(np.sum(overhang_faces)),
            "overhang_ratio": float(overhang_ratio),
            "critical_overhangs": int(np.sum(angles_degrees > 60))
        }
    
    def _check_base_stability(self, mesh: trimesh.Trimesh) -> Dict:
        """檢查底座穩定性"""
        # 獲取模型底部
        vertices = mesh.vertices
        min_z = np.min(vertices[:, 2])
        bottom_vertices = vertices[vertices[:, 2] <= min_z + 0.1]
        
        # 計算底部面積
        bottom_area = len(bottom_vertices) * mesh.scale[0] * mesh.scale[1]
        
        # 計算重心
        centroid = mesh.centroid
        
        # 檢查重心是否在底座範圍內
        bottom_bounds = mesh.bounds
        center_of_bottom = np.array([
            (bottom_bounds[0][0] + bottom_bounds[1][0]) / 2,
            (bottom_bounds[0][1] + bottom_bounds[1][1]) / 2,
            min_z
        ])
        
        stability_score = self._calculate_stability_score(centroid, center_of_bottom, bottom_area)
        
        return {
            "bottom_area": float(bottom_area),
            "center_of_mass": centroid.tolist(),
            "center_of_bottom": center_of_bottom.tolist(),
            "stability_score": float(stability_score),
            "needs_base": stability_score < 0.7
        }
    
    def _calculate_stability_score(self, centroid: np.ndarray, base_center: np.ndarray, base_area: float) -> float:
        """計算穩定性分數"""
        # 簡化的穩定性計算
        distance_from_center = np.linalg.norm(centroid[:2] - base_center[:2])
        max_distance = np.sqrt(base_area / np.pi)  # 假設圓形底座
        
        if max_distance == 0:
            return 0.0
        
        stability = max(0, 1 - (distance_from_center / max_distance))
        return stability
    
    def _check_normal_consistency(self, face_normals: np.ndarray) -> Dict:
        """檢查法線一致性"""
        # 計算法線的標準差
        normal_std = np.std(face_normals, axis=0)
        consistency_score = 1.0 / (1.0 + np.linalg.norm(normal_std))
        
        return {
            "consistency_score": float(consistency_score),
            "normal_std": normal_std.tolist(),
            "is_consistent": consistency_score > 0.8
        }
    
    def _get_dimensions(self, mesh: trimesh.Trimesh) -> Dict:
        """獲取模型尺寸"""
        bounds = mesh.bounds
        dimensions = bounds[1] - bounds[0]
        
        return {
            "width": float(dimensions[0]),
            "height": float(dimensions[1]),
            "depth": float(dimensions[2]),
            "max_dimension": float(np.max(dimensions)),
            "min_dimension": float(np.min(dimensions)),
            "aspect_ratio": float(np.max(dimensions) / np.min(dimensions)) if np.min(dimensions) > 0 else 0
        }
    
    def _get_mesh_info(self, mesh: trimesh.Trimesh) -> Dict:
        """獲取網格信息"""
        return {
            "vertices": len(mesh.vertices),
            "faces": len(mesh.faces),
            "edges": len(mesh.edges),
            "volume": float(mesh.volume),
            "surface_area": float(mesh.area),
            "bounds": mesh.bounds.tolist(),
            "centroid": mesh.centroid.tolist()
        }
    
    def _calculate_printability_score(self, basic: Dict, geometry: Dict, printability: Dict) -> int:
        """計算可打印性總分"""
        score = 100
        
        # 基本檢查扣分
        if not basic["is_watertight"]:
            score -= 30
        if not basic["is_winding_consistent"]:
            score -= 20
        if basic["volume"] <= 0:
            score -= 50
        
        # 幾何檢查扣分
        if geometry["non_manifold_edges"] > 0:
            score -= 15
        if geometry["self_intersections"] > 0:
            score -= 20
        if not geometry["normal_consistency"]["is_consistent"]:
            score -= 10
        
        # 打印性檢查扣分
        wall_thickness = printability["wall_thickness"]
        if wall_thickness["thin_wall_ratio"] > 0.1:
            score -= 15
        
        overhangs = printability["overhangs"]
        if overhangs["overhang_ratio"] > 0.3:
            score -= 20
        
        if printability["base_stability"]["needs_base"]:
            score -= 10
        
        return max(0, score)
    
    def _get_printability_level(self, score: int) -> str:
        """獲取可打印性等級"""
        if score >= 80:
            return "優秀"
        elif score >= 60:
            return "良好"
        elif score >= 40:
            return "一般"
        elif score >= 20:
            return "較差"
        else:
            return "不可打印"
    
    def _identify_fixes_needed(self, basic: Dict, geometry: Dict, printability: Dict) -> List[str]:
        """識別需要的修復"""
        fixes = []
        
        if not basic["is_watertight"]:
            fixes.append("需要修復非封閉模型")
        
        if geometry["non_manifold_edges"] > 0:
            fixes.append("需要修復非流形邊")
        
        if geometry["self_intersections"] > 0:
            fixes.append("需要修復自交問題")
        
        if printability["wall_thickness"]["thin_wall_ratio"] > 0.1:
            fixes.append("需要加厚薄壁")
        
        if printability["overhangs"]["overhang_ratio"] > 0.3:
            fixes.append("需要添加支撐結構")
        
        if printability["base_stability"]["needs_base"]:
            fixes.append("需要添加底座")
        
        return fixes
    
    def auto_fix_mesh(self, mesh_path: str, output_path: str) -> Dict:
        """自動修復模型"""
        try:
            mesh = trimesh.load(mesh_path)
            fixed_mesh = self._apply_fixes(mesh)
            
            # 保存修復後的模型
            fixed_mesh.export(output_path)
            
            # 重新檢查
            new_analysis = self.check_printability(output_path)
            
            return {
                "success": True,
                "original_analysis": self.check_printability(mesh_path),
                "fixed_analysis": new_analysis,
                "improvement": new_analysis["total_score"] - self.check_printability(mesh_path)["total_score"]
            }
            
        except Exception as e:
            return {"error": f"修復失敗: {str(e)}"}
    
    def _apply_fixes(self, mesh: trimesh.Trimesh) -> trimesh.Trimesh:
        """應用修復"""
        # 修復非封閉模型
        if not mesh.is_watertight:
            mesh = self._fix_watertight(mesh)
        
        # 修復非流形邊
        if len(mesh.nonmanifold_edges) > 0:
            mesh = self._fix_nonmanifold(mesh)
        
        # 修復法線
        if not mesh.is_winding_consistent:
            mesh = self._fix_normals(mesh)
        
        # 添加底座
        if self._needs_base(mesh):
            mesh = self._add_base(mesh)
        
        return mesh
    
    def _fix_watertight(self, mesh: trimesh.Trimesh) -> trimesh.Trimesh:
        """修復非封閉模型"""
        # 填充孔洞
        mesh.fill_holes()
        return mesh
    
    def _fix_nonmanifold(self, mesh: trimesh.Trimesh) -> trimesh.Trimesh:
        """修復非流形邊"""
        # 移除非流形邊
        mesh.remove_degenerate_faces()
        mesh.remove_duplicate_faces()
        mesh.remove_infinite_values()
        return mesh
    
    def _fix_normals(self, mesh: trimesh.Trimesh) -> trimesh.Trimesh:
        """修復法線"""
        mesh.fix_normals()
        return mesh
    
    def _needs_base(self, mesh: trimesh.Trimesh) -> bool:
        """檢查是否需要底座"""
        # 簡化檢查
        return mesh.centroid[2] > mesh.bounds[1][2] * 0.8
    
    def _add_base(self, mesh: trimesh.Trimesh) -> trimesh.Trimesh:
        """添加底座"""
        # 創建簡單的底座
        bounds = mesh.bounds
        base_width = (bounds[1][0] - bounds[0][0]) * 1.2
        base_depth = (bounds[1][1] - bounds[0][1]) * 1.2
        base_height = self.min_base_height
        
        # 創建底座網格
        base_vertices = np.array([
            [-base_width/2, -base_depth/2, bounds[0][2] - base_height],
            [base_width/2, -base_depth/2, bounds[0][2] - base_height],
            [base_width/2, base_depth/2, bounds[0][2] - base_height],
            [-base_width/2, base_depth/2, bounds[0][2] - base_height],
            [-base_width/2, -base_depth/2, bounds[0][2]],
            [base_width/2, -base_depth/2, bounds[0][2]],
            [base_width/2, base_depth/2, bounds[0][2]],
            [-base_width/2, base_depth/2, bounds[0][2]]
        ])
        
        base_faces = np.array([
            [0, 1, 2, 3],  # 底面
            [4, 7, 6, 5],  # 頂面
            [0, 4, 5, 1],  # 側面
            [1, 5, 6, 2],  # 側面
            [2, 6, 7, 3],  # 側面
            [3, 7, 4, 0]   # 側面
        ])
        
        base_mesh = trimesh.Trimesh(vertices=base_vertices, faces=base_faces)
        
        # 合併原模型和底座
        combined_mesh = trimesh.util.concatenate([mesh, base_mesh])
        
        return combined_mesh
