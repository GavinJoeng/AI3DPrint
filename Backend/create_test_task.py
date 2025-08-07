#!/usr/bin/env python3
import os
import sys
import uuid
from datetime import datetime

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from app import app
from models.base import db
from models.task_model import Task
from models.user_model import User

def create_test_task():
    with app.app_context():
        user = User.query.first()
        if not user:
            print("创建测试用户...")
            user = User(username='test_user', email='test@example.com', is_admin=False)
            db.session.add(user)
            db.session.commit()
            print(f"创建用户成功: {user.username} (ID: {user.id})")
        
        task_uuid = str(uuid.uuid4())
        test_image_path = './static/uploads/1/567eca0f100749d4bc6d3c5ac060c9ae_test.jpg'
        test_obj_path = './static/uploads/ai_output/test_cube.obj'
        test_stl_path = './static/uploads/ai_output/test_sphere.stl'
        
        if not os.path.exists(test_image_path):
            print(f"警告: 测试图片不存在: {test_image_path}")
            test_image_path = None
        
        if not os.path.exists(test_obj_path):
            print(f"警告: 测试OBJ文件不存在: {test_obj_path}")
            test_obj_path = None
            
        if not os.path.exists(test_stl_path):
            print(f"警告: 测试STL文件不存在: {test_stl_path}")
            test_stl_path = None
        
        task = Task(
            task_uuid=task_uuid,
            photo_path=test_image_path,
            obj_path=test_obj_path,
            stl_path=test_stl_path,
            user_id=user.id,
            status='completed',
            ai_progress=100,
            conversion_progress=100,
            print_progress=100,
            created_at=datetime.utcnow(),
            updated_at=datetime.utcnow()
        )
        
        db.session.add(task)
        db.session.commit()
        
        print(f"测试任务创建成功!")
        print(f"任务ID: {task.id}")
        print(f"任务UUID: {task.task_uuid}")
        print(f"用户ID: {task.user_id}")
        print(f"状态: {task.status}")
        print(f"图片路径: {task.photo_path}")
        print(f"OBJ路径: {task.obj_path}")
        print(f"STL路径: {task.stl_path}")
        
        print(f"\n测试URL:")
        print(f"图片URL: {task.get_photo_url()}")
        print(f"OBJ URL: {task.get_obj_url()}")
        print(f"STL URL: {task.get_stl_url()}")
        
        return task

if __name__ == '__main__':
    print("=== 3D模型测试任务创建工具 ===")
    print("创建测试任务...")
    task = create_test_task()
    print("\n任务创建完成！")
    print("现在您可以:")
    print("1. 启动后端服务: python app.py")
    print("2. 启动前端服务: cd ../Frontend && npm run dev")
    print("3. 访问任务列表页面查看测试任务")
    print("4. 测试3D模型预览功能")
