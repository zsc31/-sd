# 创建默认风险同意书模板
import os
import django

# 设置Django环境
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

from apps.booking.models import RiskAgreement
from apps.authentication.models import User

def create_default_risk_agreement():
    """创建默认风险同意书模板"""
    
    # 获取系统管理员用户
    admin_user = User.objects.filter(role='SYS_ADMIN').first()
    if not admin_user:
        admin_user = User.objects.filter(is_superuser=True).first()
    
    if not admin_user:
        print("错误：未找到管理员用户，请先创建管理员用户")
        return
    
    # 检查是否已存在风险同意书
    if RiskAgreement.objects.filter(is_active=True).exists():
        print("已存在有效的风险同意书模板")
        return
    
    # 创建默认风险同意书内容
    content = """高风险设备使用风险同意书

尊敬的用户：

为确保实验室安全和您的人身安全，在使用高风险设备前，请仔细阅读并同意以下条款：

一、风险告知
1. 高风险设备具有一定的安全风险，可能对人身安全造成伤害
2. 使用过程中可能存在电击、机械伤害、化学伤害等风险
3. 不当操作可能导致设备损坏或人员伤亡

二、使用要求
1. 必须在指导教师或实验室管理员指导下使用设备
2. 严格按照设备操作规程进行操作
3. 使用前必须进行安全检查
4. 发现异常情况立即停止使用并报告

三、安全责任
1. 使用者承诺已充分了解设备风险
2. 使用者承诺严格遵守安全操作规程
3. 因违规操作造成的后果由使用者承担相应责任
4. 实验室将提供必要的安全防护措施和指导

四、紧急处理
1. 发生意外立即停止操作并呼救
2. 按照应急预案进行处理
3. 及时报告实验室管理员和相关部门

本人已仔细阅读并完全理解上述内容，同意承担相应的安全责任，并承诺严格遵守安全操作规程。

签署即表示同意以上所有条款。"""
    
    # 创建风险同意书
    agreement = RiskAgreement.objects.create(
        title='高风险设备使用风险同意书',
        content=content,
        version='1.0',
        is_active=True,
        created_by=admin_user
    )
    
    print(f"成功创建默认风险同意书模板: {agreement.title} v{agreement.version}")
    print(f"创建者: {admin_user.real_name}")

if __name__ == '__main__':
    create_default_risk_agreement()