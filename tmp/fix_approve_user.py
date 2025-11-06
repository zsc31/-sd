#!/usr/bin/env python3
"""修改approve_user函数，添加重复用户检查"""

import re

# 读取原文件
with open('/e/AAAAAAA/programm/Control_System/apps/authentication/views.py', 'r', encoding='utf-8') as f:
    content = f.read()

# 新的approve部分代码
new_approve_code = '''        if action == 'approve':
            # 检查是否已存在相同用户名或学号的用户
            username_exists = User.objects.filter(username=pending_user.username).exists()
            student_id_exists = User.objects.filter(student_id=pending_user.student_id).exists() if pending_user.student_id else False

            if username_exists or student_id_exists:
                error_msg = '用户已存在，'
                if username_exists:
                    error_msg += f'用户名 "{pending_user.username}" '
                if student_id_exists:
                    error_msg += f'学号 "{pending_user.student_id}" '
                error_msg += '已被使用'
                return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)

            # 创建正式用户
            try:
                user = User.objects.create(
                    username=pending_user.username,
                    password=pending_user.password,  # 已加密的密码
                    real_name=pending_user.real_name,
                    phone=pending_user.phone,
                    department=pending_user.department,
                    role=pending_user.role,
                    student_id=pending_user.student_id,
                    email=pending_user.email,
                    is_active=True
                )
                # 创建用户档案
                UserProfile.objects.create(user=user)

                # 关联管理的实验室
                if pending_user.managed_labs:
                    for lab_id in pending_user.managed_labs:
                        try:
                            lab = Laboratory.objects.get(id=lab_id)
                            lab.manager.add(user)
                        except Laboratory.DoesNotExist:
                            pass  # 跳过不存在的实验室

                pending_user.status = 'APPROVED'
                pending_user.approved_by = request.user
                pending_user.processed_at = timezone.now()
                pending_user.save()

                log_user_action(request.user, 'APPROVE_USER', f'审核通过用户: {pending_user.real_name}({pending_user.username})', request)
                return Response({'message': '用户审核通过，账户已创建'})

            except IntegrityError as e:
                error_msg = '创建用户失败：'
                if 'username' in str(e).lower():
                    error_msg += f'用户名 "{pending_user.username}" 已被使用'
                elif 'student_id' in str(e).lower():
                    error_msg += f'学号 "{pending_user.student_id}" 已被使用'
                else:
                    error_msg += '用户信息已存在'
                return Response({'error': error_msg}, status=status.HTTP_400_BAD_REQUEST)'''

# 使用正则表达式匹配并替换approve部分
# 从 if action == 'approve': 到 return Response({'message': '用户审核通过，账户已创建'})
pattern = r'(        if action == \'approve\'\:\s*\n(?:.*\n)*?            return Response\(\{\'message\': \'用户审核通过，账户已创建\'\}\))'

replacement = new_approve_code

# 替换
new_content = re.sub(pattern, replacement, content, flags=re.MULTILINE | re.DOTALL)

# 写入新文件
with open('/e/AAAAAAA/programm/Control_System/apps/authentication/views.py', 'w', encoding='utf-8') as f:
    f.write(new_content)

print("✅ 修改完成")
