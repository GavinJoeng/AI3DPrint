import os
import shutil
import uuid
from datetime import datetime
from werkzeug.utils import secure_filename
from utils.logger import logger
from config.config import Config


class FileService:
    """文件管理服務"""
    
    # 支持的文件格式
    ALLOWED_EXTENSIONS = {'png', 'jpg', 'jpeg', 'gif', 'bmp'}
    OUTPUT_FORMATS = {'obj', 'stl', 'gcode'}
    
    @staticmethod
    def save_uploaded_file(file, user_id=None):
        """保存上傳的文件"""
        try:
            if not file or file.filename == '':
                raise ValueError("沒有選擇文件")
            
            # 檢查文件格式
            filename = secure_filename(file.filename)
            ext = filename.rsplit('.', 1)[1].lower()
            if ext not in FileService.ALLOWED_EXTENSIONS:
                raise ValueError(f"不支持的文件格式: {ext}")
            
            # 生成唯一文件名
            unique_filename = f"{uuid.uuid4().hex}_{filename}"
            
            # 創建用戶目錄
            user_dir = os.path.join(Config.UPLOAD_FOLDER, str(user_id) if user_id else 'guest')
            os.makedirs(user_dir, exist_ok=True)
            
            # 保存文件
            file_path = os.path.join(user_dir, unique_filename)
            file.save(file_path)
            
            logger.info(f"文件保存成功: {file_path}")
            return file_path
            
        except Exception as e:
            logger.error(f"文件保存失敗: {e}")
            raise
    
    @staticmethod
    def copy_to_ai_folder(file_path, task_uuid):
        """將文件複製到AI處理文件夾"""
        try:
            # AI處理文件夾路徑
            ai_folder = os.path.join(Config.UPLOAD_FOLDER, 'ai_processing')
            os.makedirs(ai_folder, exist_ok=True)
            
            # 生成AI處理文件路徑
            filename = os.path.basename(file_path)
            ai_file_path = os.path.join(ai_folder, f"{task_uuid}_{filename}")
            
            # 複製文件
            shutil.copy2(file_path, ai_file_path)
            
            logger.info(f"文件已複製到AI處理文件夾: {ai_file_path}")
            return ai_file_path
            
        except Exception as e:
            logger.error(f"複製文件到AI文件夾失敗: {e}")
            raise
    
    @staticmethod
    def check_ai_output(task_uuid, timeout_minutes=30):
        """檢查AI輸出文件是否存在"""
        try:
            ai_output_folder = os.path.join(Config.UPLOAD_FOLDER, 'ai_output')
            obj_file_path = os.path.join(ai_output_folder, f"{task_uuid}.obj")
            
            if os.path.exists(obj_file_path):
                logger.info(f"AI輸出文件已生成: {obj_file_path}")
                return obj_file_path
            else:
                logger.info(f"AI輸出文件尚未生成: {obj_file_path}")
                return None
                
        except Exception as e:
            logger.error(f"檢查AI輸出文件失敗: {e}")
            return None
    
    @staticmethod
    def convert_obj_to_stl(obj_path, task_uuid):
        """將OBJ文件轉換為STL文件"""
        try:
            # 這裡應該調用實際的轉換工具
            # 例如使用trimesh或其他3D處理庫
            import trimesh
            
            # 載入OBJ文件
            mesh = trimesh.load(obj_path)
            
            # 生成STL文件路徑
            stl_folder = os.path.join(Config.UPLOAD_FOLDER, 'stl_files')
            os.makedirs(stl_folder, exist_ok=True)
            stl_path = os.path.join(stl_folder, f"{task_uuid}.stl")
            
            # 導出為STL
            mesh.export(stl_path)
            
            logger.info(f"OBJ轉STL成功: {stl_path}")
            return stl_path
            
        except Exception as e:
            logger.error(f"OBJ轉STL失敗: {e}")
            raise
    
    @staticmethod
    def generate_gcode(stl_path, task_uuid, print_settings=None):
        """生成G-code文件"""
        try:
            # 這裡應該調用切片軟件（如Cura Engine）
            # 簡化實現，實際應該調用切片API
            
            gcode_folder = os.path.join(Config.UPLOAD_FOLDER, 'gcode_files')
            os.makedirs(gcode_folder, exist_ok=True)
            gcode_path = os.path.join(gcode_folder, f"{task_uuid}.gcode")
            
            # 模擬G-code生成
            with open(gcode_path, 'w') as f:
                f.write("; Generated G-code\n")
                f.write("; Task UUID: " + task_uuid + "\n")
                f.write("; Generated at: " + datetime.utcnow().isoformat() + "\n")
                f.write("G28 ; Home all axes\n")
                f.write("G1 Z5 F5000 ; Lift nozzle\n")
                f.write("; ... more gcode commands ...\n")
            
            logger.info(f"G-code生成成功: {gcode_path}")
            return gcode_path
            
        except Exception as e:
            logger.error(f"G-code生成失敗: {e}")
            raise
    
    @staticmethod
    def cleanup_temp_files(file_paths):
        """清理臨時文件"""
        try:
            for file_path in file_paths:
                if os.path.exists(file_path):
                    os.remove(file_path)
                    logger.info(f"臨時文件已清理: {file_path}")
        except Exception as e:
            logger.error(f"清理臨時文件失敗: {e}")
    
    @staticmethod
    def get_file_size(file_path):
        """獲取文件大小（MB）"""
        try:
            if os.path.exists(file_path):
                size_bytes = os.path.getsize(file_path)
                return round(size_bytes / (1024 * 1024), 2)
            return 0
        except Exception as e:
            logger.error(f"獲取文件大小失敗: {e}")
            return 0
    
    @staticmethod
    def validate_file(file):
        """驗證文件"""
        try:
            # 檢查文件是否存在
            if not file or file.filename == '':
                return False, "沒有選擇文件"
            
            # 檢查文件格式
            filename = secure_filename(file.filename)
            if '.' not in filename:
                return False, "文件沒有副檔名"
            
            ext = filename.rsplit('.', 1)[1].lower()
            if ext not in FileService.ALLOWED_EXTENSIONS:
                return False, f"不支持的文件格式: {ext}"
            
            # 檢查文件大小
            file.seek(0, 2)  # 移動到文件末尾
            size = file.tell()
            file.seek(0)  # 重置到文件開頭
            
            max_size = 10 * 1024 * 1024  # 10MB
            if size > max_size:
                return False, f"文件過大，最大允許 {max_size/1024/1024}MB"
            
            return True, "文件驗證通過"
            
        except Exception as e:
            logger.error(f"文件驗證失敗: {e}")
            return False, f"文件驗證失敗: {str(e)}" 