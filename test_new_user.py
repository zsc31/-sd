#!/usr/bin/env python
import os
import django
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.authentication.models import PendingUser

# 创建一个全新的用户
new_pending = PendingUser.objects.create(
    username='newtestuser',
    password='pbkdf2_sha256$...',
    real_name='新用户',
    phone='13999999999',
    department='新学院',
    role='["STUDENT"]',
    student_id='8888888888',
    email='newuser@example.com',
    status='PENDING',
    rejection_reason=''
)

print(f"创建待审核用户成功，ID: {new_pending.id}")
