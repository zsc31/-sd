#!/usr/bin/env python
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.authentication.models import PendingUser

# 创建一个重复用户名的待审核用户进行测试
existing_username = 'test_student'  # 已知存在的用户名

# 先删除已存在的待审核用户（如果存在）
PendingUser.objects.filter(username=existing_username).delete()

# 创建新的待审核用户
new_pending = PendingUser.objects.create(
    username=existing_username,
    password='pbkdf2_sha256$...',
    real_name='测试用户重复',
    phone='13835416556',
    department='测试学院',
    role='["STUDENT"]',
    student_id='9999999999',  # 新的学号
    email='test@example.com',
    status='PENDING',
    rejection_reason=''
)

print(f"创建待审核用户成功，ID: {new_pending.id}")
print(f"用户名: {new_pending.username}")
print(f"学号: {new_pending.student_id}")
print(f"状态: {new_pending.status}")
