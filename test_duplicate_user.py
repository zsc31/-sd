#!/usr/bin/env python
import os
import django
import sys
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.authentication.models import PendingUser

# 创建一个重复学号的待审核用户进行测试
existing_student_id = '2023631002'  # 已知存在的学号

# 先删除已存在的待审核用户（如果存在）
PendingUser.objects.filter(student_id=existing_student_id).delete()

# 创建新的待审核用户
new_pending = PendingUser.objects.create(
    username='zsc_test',
    password='pbkdf2_sha256$...',  # 假设是加密后的密码
    real_name='测试用户重复',
    phone='13835416556',
    department='测试学院',
    role='["STUDENT"]',
    student_id=existing_student_id,  # 重复的学号
    email='test@example.com',
    status='PENDING',
    rejection_reason=''
)

print(f"创建待审核用户成功，ID: {new_pending.id}")
print(f"用户名: {new_pending.username}")
print(f"学号: {new_pending.student_id}")
print(f"状态: {new_pending.status}")
