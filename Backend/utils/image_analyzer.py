import cv2
import numpy as np
from PIL import Image
import mediapipe as mp
from typing import Dict, Tuple, List
import math


class ImageAnalyzer:
    """圖片分析器 - 評估上傳圖片的適用性"""
    
    def __init__(self):
        self.mp_pose = mp.solutions.pose
        self.mp_face = mp.solutions.face_detection
        self.pose = self.mp_pose.Pose(
            static_image_mode=True,
            model_complexity=2,
            enable_segmentation=True,
            min_detection_confidence=0.5
        )
        self.face_detection = self.mp_face.FaceDetection(
            model_selection=1, min_detection_confidence=0.5
        )
    
    def analyze_image(self, image_path: str) -> Dict:
        """分析圖片並返回評分和建議"""
        # 讀取圖片
        image = cv2.imread(image_path)
        if image is None:
            return {"error": "無法讀取圖片"}
        
        # 轉換為RGB
        rgb_image = cv2.cvtColor(image, cv2.COLOR_BGR2RGB)
        height, width = image.shape[:2]
        
        # 各項分析
        resolution_score = self._analyze_resolution(width, height)
        clarity_score = self._analyze_clarity(image)
        lighting_score = self._analyze_lighting(image)
        background_score = self._analyze_background(image)
        pose_score, pose_details = self._analyze_pose(rgb_image)
        face_score, face_details = self._analyze_face(rgb_image)
        occlusion_score = self._analyze_occlusion(rgb_image)
        
        # 計算總分
        total_score = self._calculate_total_score({
            'resolution': resolution_score,
            'clarity': clarity_score,
            'lighting': lighting_score,
            'background': background_score,
            'pose': pose_score,
            'face': face_score,
            'occlusion': occlusion_score
        })
        
        # 生成建議
        suggestions = self._generate_suggestions({
            'resolution': resolution_score,
            'clarity': clarity_score,
            'lighting': lighting_score,
            'background': background_score,
            'pose': pose_score,
            'face': face_score,
            'occlusion': occlusion_score,
            'pose_details': pose_details,
            'face_details': face_details
        })
        
        return {
            'total_score': total_score,
            'quality_level': self._get_quality_level(total_score),
            'detailed_scores': {
                'resolution': resolution_score,
                'clarity': clarity_score,
                'lighting': lighting_score,
                'background': background_score,
                'pose': pose_score,
                'face': face_score,
                'occlusion': occlusion_score
            },
            'suggestions': suggestions,
            'image_info': {
                'width': width,
                'height': height,
                'aspect_ratio': width / height
            }
        }
    
    def _analyze_resolution(self, width: int, height: int) -> int:
        """分析分辨率"""
        pixels = width * height
        if pixels >= 3840 * 2160:  # 4K
            return 100
        elif pixels >= 1920 * 1080:  # 1080p
            return 85
        elif pixels >= 1280 * 720:  # 720p
            return 70
        elif pixels >= 640 * 480:  # 480p
            return 50
        else:
            return 30
    
    def _analyze_clarity(self, image: np.ndarray) -> int:
        """分析清晰度 (Laplacian方差)"""
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        laplacian_var = cv2.Laplacian(gray, cv2.CV_64F).var()
        
        if laplacian_var > 500:
            return 100
        elif laplacian_var > 200:
            return 80
        elif laplacian_var > 100:
            return 60
        elif laplacian_var > 50:
            return 40
        else:
            return 20
    
    def _analyze_lighting(self, image: np.ndarray) -> int:
        """分析光照均勻度"""
        # 轉換到LAB色彩空間
        lab = cv2.cvtColor(image, cv2.COLOR_BGR2LAB)
        l_channel = lab[:, :, 0]
        
        # 計算亮度統計
        mean_brightness = np.mean(l_channel)
        std_brightness = np.std(l_channel)
        
        # 評估光照
        if 40 < mean_brightness < 200 and std_brightness < 50:
            return 100
        elif 30 < mean_brightness < 220 and std_brightness < 70:
            return 80
        elif 20 < mean_brightness < 240 and std_brightness < 90:
            return 60
        else:
            return 30
    
    def _analyze_background(self, image: np.ndarray) -> int:
        """分析背景複雜度"""
        # 使用邊緣檢測評估背景複雜度
        gray = cv2.cvtColor(image, cv2.COLOR_BGR2GRAY)
        edges = cv2.Canny(gray, 50, 150)
        edge_density = np.sum(edges > 0) / (image.shape[0] * image.shape[1])
        
        if edge_density < 0.01:  # 純色背景
            return 100
        elif edge_density < 0.05:  # 簡單背景
            return 80
        elif edge_density < 0.1:  # 中等複雜度
            return 60
        else:  # 複雜背景
            return 30
    
    def _analyze_pose(self, rgb_image: np.ndarray) -> Tuple[int, Dict]:
        """分析人體姿態"""
        results = self.pose.process(rgb_image)
        
        if not results.pose_landmarks:
            return 0, {"error": "未檢測到人體姿態"}
        
        landmarks = results.pose_landmarks.landmark
        height, width = rgb_image.shape[:2]
        
        # 檢查關鍵點可見性
        visible_landmarks = []
        for landmark in landmarks:
            if landmark.visibility > 0.5:
                visible_landmarks.append(landmark)
        
        visibility_ratio = len(visible_landmarks) / len(landmarks)
        
        # 檢查姿態完整性
        key_points = {
            'nose': landmarks[self.mp_pose.PoseLandmark.NOSE],
            'left_shoulder': landmarks[self.mp_pose.PoseLandmark.LEFT_SHOULDER],
            'right_shoulder': landmarks[self.mp_pose.PoseLandmark.RIGHT_SHOULDER],
            'left_hip': landmarks[self.mp_pose.PoseLandmark.LEFT_HIP],
            'right_hip': landmarks[self.mp_pose.PoseLandmark.RIGHT_HIP]
        }
        
        # 計算軀幹角度
        shoulder_mid = (
            (key_points['left_shoulder'].x + key_points['right_shoulder'].x) / 2,
            (key_points['left_shoulder'].y + key_points['right_shoulder'].y) / 2
        )
        hip_mid = (
            (key_points['left_hip'].x + key_points['right_hip'].x) / 2,
            (key_points['left_hip'].y + key_points['right_hip'].y) / 2
        )
        
        # 計算姿態分數
        pose_score = int(visibility_ratio * 100)
        
        return pose_score, {
            "visibility_ratio": visibility_ratio,
            "visible_landmarks": len(visible_landmarks),
            "total_landmarks": len(landmarks)
        }
    
    def _analyze_face(self, rgb_image: np.ndarray) -> Tuple[int, Dict]:
        """分析人臉"""
        results = self.face_detection.process(rgb_image)
        
        if not results.detections:
            return 0, {"error": "未檢測到人臉"}
        
        # 分析人臉大小和位置
        face_scores = []
        for detection in results.detections:
            bbox = detection.location_data.relative_bounding_box
            face_area = bbox.width * bbox.height
            
            # 評估人臉大小
            if face_area > 0.1:  # 人臉佔圖片10%以上
                face_scores.append(100)
            elif face_area > 0.05:  # 5-10%
                face_scores.append(80)
            elif face_area > 0.02:  # 2-5%
                face_scores.append(60)
            else:
                face_scores.append(40)
        
        avg_face_score = np.mean(face_scores) if face_scores else 0
        
        return int(avg_face_score), {
            "face_count": len(results.detections),
            "face_areas": [detection.location_data.relative_bounding_box.width * 
                          detection.location_data.relative_bounding_box.height 
                          for detection in results.detections]
        }
    
    def _analyze_occlusion(self, rgb_image: np.ndarray) -> int:
        """分析遮擋情況"""
        # 使用姿態檢測結果分析遮擋
        results = self.pose.process(rgb_image)
        
        if not results.pose_landmarks:
            return 50  # 無法檢測，給中等分數
        
        landmarks = results.pose_landmarks.landmark
        
        # 檢查手部遮擋
        left_wrist = landmarks[self.mp_pose.PoseLandmark.LEFT_WRIST]
        right_wrist = landmarks[self.mp_pose.PoseLandmark.RIGHT_WRIST]
        nose = landmarks[self.mp_pose.PoseLandmark.NOSE]
        
        # 如果手腕在臉部附近，可能有遮擋
        occlusion_score = 100
        for wrist in [left_wrist, right_wrist]:
            if wrist.visibility > 0.5:
                distance = math.sqrt((wrist.x - nose.x)**2 + (wrist.y - nose.y)**2)
                if distance < 0.1:  # 手腕靠近臉部
                    occlusion_score -= 20
        
        return max(occlusion_score, 0)
    
    def _calculate_total_score(self, scores: Dict[str, int]) -> int:
        """計算總分"""
        weights = {
            'resolution': 0.15,
            'clarity': 0.20,
            'lighting': 0.15,
            'background': 0.10,
            'pose': 0.20,
            'face': 0.15,
            'occlusion': 0.05
        }
        
        total_score = 0
        for key, weight in weights.items():
            if key in scores:
                total_score += scores[key] * weight
        
        return int(total_score)
    
    def _get_quality_level(self, score: int) -> str:
        """獲取質量等級"""
        if score >= 80:
            return "優秀"
        elif score >= 60:
            return "良好"
        elif score >= 40:
            return "一般"
        else:
            return "較差"
    
    def _generate_suggestions(self, analysis: Dict) -> List[str]:
        """生成改進建議"""
        suggestions = []
        
        # 分辨率建議
        if analysis.get('resolution', 0) < 70:
            suggestions.append("建議使用更高分辨率的圖片（至少720p）")
        
        # 清晰度建議
        if analysis.get('clarity', 0) < 60:
            suggestions.append("圖片較模糊，請確保拍攝時相機穩定")
        
        # 光照建議
        if analysis.get('lighting', 0) < 60:
            suggestions.append("光照不均勻，建議在光線充足、均勻的環境下拍攝")
        
        # 背景建議
        if analysis.get('background', 0) < 60:
            suggestions.append("背景較複雜，建議使用純色背景")
        
        # 姿態建議
        if analysis.get('pose', 0) < 60:
            suggestions.append("人體姿態不完整，請確保全身在畫面中")
        
        # 人臉建議
        if analysis.get('face', 0) < 60:
            suggestions.append("人臉較小或不明顯，請靠近拍攝或調整角度")
        
        # 遮擋建議
        if analysis.get('occlusion', 0) < 60:
            suggestions.append("檢測到遮擋，請避免手部或其他物體遮擋臉部")
        
        if not suggestions:
            suggestions.append("圖片質量良好，可以直接使用")
        
        return suggestions
