from flask import Blueprint, request, jsonify
from utils.image_analyzer import ImageAnalyzer
from utils.printability_checker import PrintabilityChecker
from utils.progressive_preview import ProgressivePreview
from utils.scale_calibrator import ScaleCalibrator
from utils.sla_manager import SLAManager
import os
import uuid

innovation_bp = Blueprint('innovation', __name__)

# 初始化各個創新功能模組
image_analyzer = ImageAnalyzer()
printability_checker = PrintabilityChecker()
progressive_preview = ProgressivePreview()
scale_calibrator = ScaleCalibrator()
sla_manager = SLAManager()


@innovation_bp.route('/analyze-image', methods=['POST'])
def analyze_image():
    """上傳適用性評分器"""
    try:
        if 'file' not in request.files:
            return jsonify({'error': '沒有上傳文件'}), 400
        
        file = request.files['file']
        if file.filename == '':
            return jsonify({'error': '沒有選擇文件'}), 400
        
        # 保存上傳的文件
        filename = f"{uuid.uuid4()}_{file.filename}"
        upload_path = os.path.join('static/uploads', filename)
        os.makedirs(os.path.dirname(upload_path), exist_ok=True)
        file.save(upload_path)
        
        # 分析圖片
        analysis_result = image_analyzer.analyze_image(upload_path)
        
        return jsonify({
            'success': True,
            'analysis': analysis_result,
            'file_path': upload_path
        })
        
    except Exception as e:
        return jsonify({'error': f'圖片分析失敗: {str(e)}'}), 500


@innovation_bp.route('/check-printability', methods=['POST'])
def check_printability():
    """可打印性檢查"""
    try:
        data = request.get_json()
        mesh_path = data.get('mesh_path')
        
        if not mesh_path or not os.path.exists(mesh_path):
            return jsonify({'error': '模型文件不存在'}), 400
        
        # 檢查可打印性
        printability_result = printability_checker.check_printability(mesh_path)
        
        return jsonify({
            'success': True,
            'printability': printability_result
        })
        
    except Exception as e:
        return jsonify({'error': f'可打印性檢查失敗: {str(e)}'}), 500


@innovation_bp.route('/auto-fix', methods=['POST'])
def auto_fix_mesh():
    """自動修復模型"""
    try:
        data = request.get_json()
        mesh_path = data.get('mesh_path')
        
        if not mesh_path or not os.path.exists(mesh_path):
            return jsonify({'error': '模型文件不存在'}), 400
        
        # 生成修復後的文件路徑
        base_name = os.path.splitext(os.path.basename(mesh_path))[0]
        fixed_path = os.path.join(os.path.dirname(mesh_path), f'{base_name}_fixed.obj')
        
        # 自動修復
        fix_result = printability_checker.auto_fix_mesh(mesh_path, fixed_path)
        
        return jsonify({
            'success': True,
            'fix_result': fix_result,
            'fixed_path': fixed_path
        })
        
    except Exception as e:
        return jsonify({'error': f'自動修復失敗: {str(e)}'}), 500


@innovation_bp.route('/generate-previews', methods=['POST'])
def generate_previews():
    """生成漸進式預覽"""
    try:
        data = request.get_json()
        mesh_path = data.get('mesh_path')
        task_id = data.get('task_id', str(uuid.uuid4()))
        
        if not mesh_path or not os.path.exists(mesh_path):
            return jsonify({'error': '模型文件不存在'}), 400
        
        # 生成預覽
        preview_result = progressive_preview.generate_preview_levels(mesh_path, task_id)
        
        return jsonify({
            'success': True,
            'preview_result': preview_result,
            'task_id': task_id
        })
        
    except Exception as e:
        return jsonify({'error': f'預覽生成失敗: {str(e)}'}), 500


@innovation_bp.route('/preview-status/<task_id>', methods=['GET'])
def get_preview_status(task_id):
    """獲取預覽加載狀態"""
    try:
        status = progressive_preview.get_loading_status(task_id)
        return jsonify({
            'success': True,
            'status': status
        })
        
    except Exception as e:
        return jsonify({'error': f'獲取預覽狀態失敗: {str(e)}'}), 500


@innovation_bp.route('/calibrate-scale', methods=['POST'])
def calibrate_scale():
    """尺寸校準"""
    try:
        data = request.get_json()
        calibration_type = data.get('type')
        mesh_path = data.get('mesh_path')
        
        if not mesh_path or not os.path.exists(mesh_path):
            return jsonify({'error': '模型文件不存在'}), 400
        
        result = None
        
        if calibration_type == 'height':
            target_height = data.get('target_height')
            reference_height = data.get('reference_height')
            result = scale_calibrator.calibrate_from_height(mesh_path, target_height, reference_height)
            
        elif calibration_type == 'reference_object':
            image_path = data.get('image_path')
            reference_type = data.get('reference_type')
            target_size = data.get('target_size')
            result = scale_calibrator.calibrate_from_reference_object(
                image_path, mesh_path, reference_type, target_size
            )
            
        elif calibration_type == 'aruco':
            image_path = data.get('image_path')
            marker_size = data.get('marker_size', 50.0)
            result = scale_calibrator.calibrate_from_aruco_marker(image_path, mesh_path, marker_size)
            
        else:
            return jsonify({'error': f'不支持的校準類型: {calibration_type}'}), 400
        
        return jsonify({
            'success': True,
            'calibration_result': result
        })
        
    except Exception as e:
        return jsonify({'error': f'尺寸校準失敗: {str(e)}'}), 500


@innovation_bp.route('/validate-calibration', methods=['POST'])
def validate_calibration():
    """驗證校準結果"""
    try:
        data = request.get_json()
        original_path = data.get('original_path')
        calibrated_path = data.get('calibrated_path')
        expected_height = data.get('expected_height')
        
        if not all([original_path, calibrated_path, expected_height]):
            return jsonify({'error': '缺少必要參數'}), 400
        
        validation_result = scale_calibrator.validate_calibration(
            original_path, calibrated_path, expected_height
        )
        
        return jsonify({
            'success': True,
            'validation_result': validation_result
        })
        
    except Exception as e:
        return jsonify({'error': f'驗證失敗: {str(e)}'}), 500


@innovation_bp.route('/register-task', methods=['POST'])
def register_task():
    """註冊SLA任務"""
    try:
        data = request.get_json()
        task_id = data.get('task_id')
        task_type = data.get('task_type', 'ai_processing')
        
        if not task_id:
            return jsonify({'error': '缺少任務ID'}), 400
        
        result = sla_manager.register_task(task_id, task_type)
        
        return jsonify({
            'success': True,
            'registration_result': result
        })
        
    except Exception as e:
        return jsonify({'error': f'任務註冊失敗: {str(e)}'}), 500


@innovation_bp.route('/start-task/<task_id>', methods=['POST'])
def start_task(task_id):
    """開始SLA任務"""
    try:
        result = sla_manager.start_task(task_id)
        return jsonify({
            'success': True,
            'start_result': result
        })
        
    except Exception as e:
        return jsonify({'error': f'任務啟動失敗: {str(e)}'}), 500


@innovation_bp.route('/complete-task/<task_id>', methods=['POST'])
def complete_task(task_id):
    """完成SLA任務"""
    try:
        data = request.get_json()
        success = data.get('success', True)
        error_message = data.get('error_message')
        
        result = sla_manager.complete_task(task_id, success, error_message)
        
        return jsonify({
            'success': True,
            'completion_result': result
        })
        
    except Exception as e:
        return jsonify({'error': f'任務完成失敗: {str(e)}'}), 500


@innovation_bp.route('/task-status/<task_id>', methods=['GET'])
def get_task_status(task_id):
    """獲取任務狀態"""
    try:
        status = sla_manager.get_task_status(task_id)
        return jsonify({
            'success': True,
            'task_status': status
        })
        
    except Exception as e:
        return jsonify({'error': f'獲取任務狀態失敗: {str(e)}'}), 500


@innovation_bp.route('/sla-stats', methods=['GET'])
def get_sla_stats():
    """獲取SLA統計"""
    try:
        stats = sla_manager.get_sla_stats()
        return jsonify({
            'success': True,
            'sla_stats': stats
        })
        
    except Exception as e:
        return jsonify({'error': f'獲取SLA統計失敗: {str(e)}'}), 500


@innovation_bp.route('/innovation-summary', methods=['GET'])
def get_innovation_summary():
    """獲取創新功能摘要"""
    try:
        # 獲取各項創新功能的統計數據
        sla_stats = sla_manager.get_sla_stats()
        
        summary = {
            'innovation_features': {
                'upload_suitability_scorer': {
                    'description': '上傳適用性評分器',
                    'capabilities': [
                        '圖片質量評估',
                        '人體姿態檢測',
                        '光照和背景分析',
                        '智能建議生成'
                    ]
                },
                'printability_checker': {
                    'description': '可打印性檢查與自動修復',
                    'capabilities': [
                        '3D模型幾何檢查',
                        '打印性分析',
                        '自動修復功能',
                        '底座穩定性評估'
                    ]
                },
                'progressive_preview': {
                    'description': '漸進式預覽系統',
                    'capabilities': [
                        '多級精度預覽',
                        '自適應加載',
                        '設備優化',
                        '實時進度追蹤'
                    ]
                },
                'scale_calibrator': {
                    'description': '尺寸校準系統',
                    'capabilities': [
                        '多種校準方法',
                        '參考物體檢測',
                        'Aruco標記支持',
                        '精度驗證'
                    ]
                },
                'sla_manager': {
                    'description': '任務SLA管理與追蹤',
                    'capabilities': [
                        '實時性能監控',
                        '自動超時處理',
                        '重試機制',
                        '統計分析'
                    ]
                }
            },
            'performance_metrics': sla_stats,
            'technical_innovations': [
                'AI驅動的圖片質量評估',
                '智能3D模型修復',
                '漸進式加載優化',
                '多模式尺寸校準',
                '實時SLA監控'
            ]
        }
        
        return jsonify({
            'success': True,
            'innovation_summary': summary
        })
        
    except Exception as e:
        return jsonify({'error': f'獲取創新摘要失敗: {str(e)}'}), 500
