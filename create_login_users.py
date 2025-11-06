#!/usr/bin/env python3
"""
为测试用户设置密码，以便前端登录测试
"""
import os
import sys
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from django.contrib.auth import get_user_model

User = get_user_model()

def setup_test_users():
    """为测试用户设置密码"""
    print("🔐 设置测试用户密码...")
    
    users_data = [
        {
            'username': 'test_student',
            'password': '123456',
            'role': 'STUDENT',
            'description': '学生用户'
        },
        {
            'username': 'test_teacher',
            'password': '123456',
            'role': 'TEACHER',
            'description': '教师用户（可以审批）'
        },
        {
            'username': 'test_lab_admin',
            'password': '123456',
            'role': 'LAB_ADMIN',
            'description': '实验室管理员（可以审批）'
        }
    ]
    
    for user_data in users_data:
        try:
            user = User.objects.get(username=user_data['username'])
            user.set_password(user_data['password'])
            user.save()
            print(f"✅ {user_data['description']}: {user_data['username']} / {user_data['password']}")
        except User.DoesNotExist:
            print(f"❌ 用户 {user_data['username']} 不存在")
    
    print("\n🎯 测试说明:")
    print("1. 访问前端页面: http://localhost:8080")
    print("2. 使用以下账号登录:")
    print("   - 教师账号: test_teacher / 123456")
    print("   - 管理员账号: test_lab_admin / 123456")
    print("3. 登录后访问审批管理页面")
    print("4. 或者访问调试页面: http://localhost:8080/debug/approval")
    
    print("\n💡 注意:")
    print("- 只有教师和实验室管理员可以访问审批页面")
    print("- 教师可以看到自己指导的项目（3个）")
    print("- 实验室管理员需要教师先审批后才能看到")

if __name__ == '__main__':
    setup_test_users()