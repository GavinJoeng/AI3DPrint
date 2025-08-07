#!/usr/bin/env python3
import sys
sys.path.append('.')

from app import app
from models.base import db
from models.task_model import Task
from models.user_model import User

def update_gavinjoeng_task():
    with app.app_context():
        # 查找用户 gavinjoeng
        user = User.query.filter_by(username='gavinjoeng').first()
        if not user:
            print("未找到用户 gavinjoeng")
            return
        
        # 查找任务4
        task = Task.query.filter_by(id=4, user_id=user.id).first()
        if not task:
            print("未找到任务4")
            return
        
        # 更新任务状态和文件路径
        task.status = 'completed'  # 设置为已完成状态
        task.stl_path = './static/output_models/fde689f2-c2e5-4c8f-9a00-7d6509d4bc9d/output.stl'
        task.ai_progress = 100
        task.conversion_progress = 100
        task.print_progress = 100
        
        db.session.commit()
        
        print(f"任务4更新成功!")
        print(f"任务ID: {task.id}")
        print(f"用户: {user.username}")
        print(f"状态: {task.status}")
        print(f"图片路径: {task.photo_path}")
        print(f"OBJ路径: {task.obj_path}")
        print(f"STL路径: {task.stl_path}")
        
        print(f"\n测试URL:")
        print(f"图片URL: {task.get_photo_url()}")
        print(f"OBJ URL: {task.get_obj_url()}")
        print(f"STL URL: {task.get_stl_url()}")

if __name__ == '__main__':
    print("=== 更新 GavinJoeng 任务4 ===")
    update_gavinjoeng_task()
    print("\n更新完成！现在您可以:")
    print("1. 启动后端服务: python app.py")
    print("2. 启动前端服务: cd ../Frontend && npm run dev")
    print("3. 访问任务列表查看任务4")
    print("4. 测试3D模型预览功能") 