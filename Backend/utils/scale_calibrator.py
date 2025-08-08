import cv2
import numpy as np
import trimesh
from typing import Dict, List, Tuple, Optional
import json
import os
import math


class ScaleCalibrator:
    """尺寸校準系統"""
    
    def __init__(self):
        self.reference_objects = {
            'credit_card': {
                'width': 85.6,  # mm
                'height': 53.98,  # mm
                'aspect_ratio': 85.6 / 53.98
            },
            'a4_paper': {
                'width': 210,  # mm
                'height': 297,  # mm
                'aspect_ratio': 210 / 297
            },
            'coin': {
                'diameter': 25.75,  # mm (1元硬幣)
                'radius': 12.875
            },
            'aruco_marker': {
                'size': 50,  # mm (標準Aruco標記)
                'inner_size': 30  # mm
            }
        }
        
        # Aruco檢測器
        self.aruco_dict = cv2.aruco.getPredefinedDictionary(cv2.aruco.DICT_6X6_250)
        self.aruco_params = cv2.aruco.DetectorParameters()
    
    def calibrate_from_height(self, mesh_path: str, target_height: float, 
                            reference_height: float) -> Dict:
        """基於身高進行校準"""
        try:
            mesh = trimesh.load(mesh_path)
            
            # 獲取模型當前高度
            bounds = mesh.bounds
            current_height = bounds[1][1] - bounds[0][1]
            
            # 計算縮放比例
            scale_factor = target_height / reference_height
            
            # 應用縮放
            scaled_mesh = mesh.copy()
            scaled_mesh.apply_transform(trimesh.transformations.scale_matrix(scale_factor))
            
            # 保存校準後的模型
            calibrated_path = self._save_calibrated_mesh(scaled_mesh, mesh_path, 'height')
            
            return {
                'success': True,
                'original_height': float(current_height),
                'target_height': target_height,
                'scale_factor': scale_factor,
                'calibrated_path': calibrated_path,
                'calibration_method': 'height_reference'
            }
            
        except Exception as e:
            return {'error': f'身高校準失敗: {str(e)}'}
    
    def calibrate_from_reference_object(self, image_path: str, mesh_path: str, 
                                      reference_type: str, target_size: float) -> Dict:
        """基於參考物體進行校準"""
        try:
            # 檢測參考物體
            detection_result = self._detect_reference_object(image_path, reference_type)
            
            if not detection_result['success']:
                return {'error': f'無法檢測到{reference_type}參考物體'}
            
            # 獲取參考物體的像素尺寸
            ref_pixel_size = detection_result['pixel_size']
            ref_real_size = self.reference_objects[reference_type].get('width', 
                                                                      self.reference_objects[reference_type].get('diameter', 0))
            
            # 計算像素到毫米的比例
            pixels_per_mm = ref_pixel_size / ref_real_size
            
            # 估算人體在圖片中的像素高度
            person_height_pixels = self._estimate_person_height(image_path)
            
            if person_height_pixels == 0:
                return {'error': '無法估算人體高度'}
            
            # 計算實際身高
            estimated_height = person_height_pixels / pixels_per_mm
            
            # 加載並縮放3D模型
            mesh = trimesh.load(mesh_path)
            bounds = mesh.bounds
            current_height = bounds[1][1] - bounds[0][1]
            
            # 計算縮放比例
            scale_factor = estimated_height / current_height
            
            # 應用縮放
            scaled_mesh = mesh.copy()
            scaled_mesh.apply_transform(trimesh.transformations.scale_matrix(scale_factor))
            
            # 保存校準後的模型
            calibrated_path = self._save_calibrated_mesh(scaled_mesh, mesh_path, 'reference')
            
            return {
                'success': True,
                'reference_object': reference_type,
                'reference_pixel_size': ref_pixel_size,
                'reference_real_size': ref_real_size,
                'pixels_per_mm': pixels_per_mm,
                'estimated_person_height_pixels': person_height_pixels,
                'estimated_real_height': estimated_height,
                'scale_factor': scale_factor,
                'calibrated_path': calibrated_path,
                'calibration_method': 'reference_object'
            }
            
        except Exception as e:
            return {'error': f'參考物體校準失敗: {str(e)}'}
    
    def calibrate_from_aruco_marker(self, image_path: str, mesh_path: str, 
                                   marker_size: float = 50.0) -> Dict:
        """基於Aruco標記進行校準"""
        try:
            # 檢測Aruco標記
            detection_result = self._detect_aruco_marker(image_path, marker_size)
            
            if not detection_result['success']:
                return {'error': '無法檢測到Aruco標記'}
            
            # 獲取標記的像素尺寸
            marker_pixel_size = detection_result['pixel_size']
            pixels_per_mm = marker_pixel_size / marker_size
            
            # 估算人體高度
            person_height_pixels = self._estimate_person_height(image_path)
            
            if person_height_pixels == 0:
                return {'error': '無法估算人體高度'}
            
            # 計算實際身高
            estimated_height = person_height_pixels / pixels_per_mm
            
            # 加載並縮放3D模型
            mesh = trimesh.load(mesh_path)
            bounds = mesh.bounds
            current_height = bounds[1][1] - bounds[0][1]
            
            # 計算縮放比例
            scale_factor = estimated_height / current_height
            
            # 應用縮放
            scaled_mesh = mesh.copy()
            scaled_mesh.apply_transform(trimesh.transformations.scale_matrix(scale_factor))
            
            # 保存校準後的模型
            calibrated_path = self._save_calibrated_mesh(scaled_mesh, mesh_path, 'aruco')
            
            return {
                'success': True,
                'aruco_marker_size': marker_size,
                'marker_pixel_size': marker_pixel_size,
                'pixels_per_mm': pixels_per_mm,
                'estimated_person_height_pixels': person_height_pixels,
                'estimated_real_height': estimated_height,
                'scale_factor': scale_factor,
                'calibrated_path': calibrated_path,
                'calibration_method': 'aruco_marker'
            }
            
        except Exception as e:
            return {'error': f'Aruco標記校準失敗: {str(e)}'}
    
    def _detect_reference_object(self, image_path: str, reference_type: str) -> Dict:
        """檢測參考物體"""
        image = cv2.imread(image_path)
        if image is None:
            return {'success': False, 'error': '無法讀取圖片'}
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        if reference_type == 'credit_card':
            return self._detect_credit_card(gray)
        elif reference_type == 'a4_paper':
            return self._detect_a4_paper(gray)
        elif reference_type == 'coin':
            return self._detect_coin(gray)
        else:
            return {'success': False, 'error': f'不支持的參考物體類型: {reference_type}'}
    
    def _detect_credit_card(self, gray_image: np.ndarray) -> Dict:
        """檢測信用卡"""
        # 使用邊緣檢測
        edges = cv2.Canny(gray_image, 50, 150)
        
        # 查找輪廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # 尋找符合信用卡比例的矩形
        target_ratio = self.reference_objects['credit_card']['aspect_ratio']
        
        for contour in contours:
            # 近似輪廓為多邊形
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)
            
            if len(approx) == 4:  # 矩形
                # 計算邊長
                rect = cv2.minAreaRect(approx)
                width, height = rect[1]
                
                if width > 0 and height > 0:
                    ratio = max(width, height) / min(width, height)
                    
                    # 檢查比例是否接近信用卡比例
                    if abs(ratio - target_ratio) < 0.1:
                        return {
                            'success': True,
                            'pixel_size': max(width, height),
                            'detected_ratio': ratio
                        }
        
        return {'success': False, 'error': '未檢測到信用卡'}
    
    def _detect_a4_paper(self, gray_image: np.ndarray) -> Dict:
        """檢測A4紙"""
        # 使用邊緣檢測
        edges = cv2.Canny(gray_image, 50, 150)
        
        # 查找輪廓
        contours, _ = cv2.findContours(edges, cv2.RETR_EXTERNAL, cv2.CHAIN_APPROX_SIMPLE)
        
        # 尋找符合A4紙比例的矩形
        target_ratio = self.reference_objects['a4_paper']['aspect_ratio']
        
        for contour in contours:
            # 近似輪廓為多邊形
            epsilon = 0.02 * cv2.arcLength(contour, True)
            approx = cv2.approxPolyDP(contour, epsilon, True)
            
            if len(approx) == 4:  # 矩形
                # 計算邊長
                rect = cv2.minAreaRect(approx)
                width, height = rect[1]
                
                if width > 0 and height > 0:
                    ratio = max(width, height) / min(width, height)
                    
                    # 檢查比例是否接近A4紙比例
                    if abs(ratio - target_ratio) < 0.1:
                        return {
                            'success': True,
                            'pixel_size': max(width, height),
                            'detected_ratio': ratio
                        }
        
        return {'success': False, 'error': '未檢測到A4紙'}
    
    def _detect_coin(self, gray_image: np.ndarray) -> Dict:
        """檢測硬幣"""
        # 使用霍夫圓檢測
        circles = cv2.HoughCircles(
            gray_image,
            cv2.HOUGH_GRADIENT,
            dp=1,
            minDist=50,
            param1=50,
            param2=30,
            minRadius=20,
            maxRadius=100
        )
        
        if circles is not None:
            circles = np.round(circles[0, :]).astype("int")
            
            # 選擇最大的圓（假設是硬幣）
            largest_circle = max(circles, key=lambda x: x[2])
            radius = largest_circle[2]
            
            return {
                'success': True,
                'pixel_size': radius * 2,  # 直徑
                'radius': radius
            }
        
        return {'success': False, 'error': '未檢測到硬幣'}
    
    def _detect_aruco_marker(self, image_path: str, marker_size: float) -> Dict:
        """檢測Aruco標記"""
        image = cv2.imread(image_path)
        if image is None:
            return {'success': False, 'error': '無法讀取圖片'}
        
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        
        # 檢測Aruco標記
        corners, ids, rejected = cv2.aruco.detectMarkers(gray, self.aruco_dict, parameters=self.aruco_params)
        
        if ids is not None and len(ids) > 0:
            # 選擇第一個檢測到的標記
            marker_corners = corners[0][0]
            
            # 計算標記的像素尺寸
            width = np.linalg.norm(marker_corners[1] - marker_corners[0])
            height = np.linalg.norm(marker_corners[3] - marker_corners[0])
            pixel_size = max(width, height)
            
            return {
                'success': True,
                'pixel_size': pixel_size,
                'marker_id': int(ids[0]),
                'corners': marker_corners.tolist()
            }
        
        return {'success': False, 'error': '未檢測到Aruco標記'}
    
    def _estimate_person_height(self, image_path: str) -> float:
        """估算圖片中的人體高度"""
        # 使用MediaPipe進行人體姿態檢測
        import mediapipe as mp
        
        mp_pose = mp.solutions.pose
        pose = mp_pose.Pose(
            static_image_mode=True,
            model_complexity=2,
            enable_segmentation=True,
            min_detection_confidence=0.5
        )
        
        image = cv2.imread(image_path)
        if image is None:
            return 0
        
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        results = pose.process(rgb_image)
        
        if not results.pose_landmarks:
            return 0
        
        landmarks = results.pose_landmarks.landmark
        height, width = image.shape[:2]
        
        # 獲取關鍵點
        nose = landmarks[mp_pose.PoseLandmark.NOSE]
        left_ankle = landmarks[mp_pose.PoseLandmark.LEFT_ANKLE]
        right_ankle = landmarks[mp_pose.PoseLandmark.RIGHT_ANKLE]
        
        # 計算身高（像素）
        head_y = nose.y * height
        foot_y = max(left_ankle.y, right_ankle.y) * height
        
        person_height_pixels = abs(head_y - foot_y)
        
        return person_height_pixels
    
    def _save_calibrated_mesh(self, mesh: trimesh.Trimesh, original_path: str, method: str) -> str:
        """保存校準後的模型"""
        # 創建校準目錄
        base_dir = os.path.dirname(original_path)
        calibrated_dir = os.path.join(base_dir, 'calibrated')
        os.makedirs(calibrated_dir, exist_ok=True)
        
        # 生成文件名
        base_name = os.path.splitext(os.path.basename(original_path))[0]
        calibrated_path = os.path.join(calibrated_dir, f'{base_name}_calibrated_{method}.obj')
        
        # 保存模型
        mesh.export(calibrated_path)
        
        return calibrated_path
    
    def validate_calibration(self, original_path: str, calibrated_path: str, 
                           expected_height: float) -> Dict:
        """驗證校準結果"""
        try:
            original_mesh = trimesh.load(original_path)
            calibrated_mesh = trimesh.load(calibrated_path)
            
            # 獲取高度
            original_bounds = original_mesh.bounds
            calibrated_bounds = calibrated_mesh.bounds
            
            original_height = original_bounds[1][1] - original_bounds[0][1]
            calibrated_height = calibrated_bounds[1][1] - calibrated_bounds[0][1]
            
            # 計算誤差
            error = abs(calibrated_height - expected_height)
            error_percentage = (error / expected_height) * 100
            
            return {
                'success': True,
                'original_height': float(original_height),
                'calibrated_height': float(calibrated_height),
                'expected_height': expected_height,
                'error': float(error),
                'error_percentage': float(error_percentage),
                'accuracy': max(0, 100 - error_percentage)
            }
            
        except Exception as e:
            return {'error': f'驗證失敗: {str(e)}'}
    
    def get_calibration_accuracy_stats(self, calibration_results: List[Dict]) -> Dict:
        """獲取校準精度統計"""
        if not calibration_results:
            return {'error': '沒有校準結果'}
        
        errors = []
        accuracies = []
        
        for result in calibration_results:
            if 'error_percentage' in result:
                errors.append(result['error_percentage'])
                accuracies.append(result.get('accuracy', 100 - result['error_percentage']))
        
        if not errors:
            return {'error': '沒有有效的校準數據'}
        
        return {
            'total_calibrations': len(calibration_results),
            'average_error': float(np.mean(errors)),
            'average_accuracy': float(np.mean(accuracies)),
            'min_error': float(np.min(errors)),
            'max_error': float(np.max(errors)),
            'std_error': float(np.std(errors)),
            'success_rate': len([e for e in errors if e < 5]) / len(errors) * 100  # 誤差小於5%的成功率
        }
