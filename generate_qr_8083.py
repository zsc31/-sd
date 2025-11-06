#!/usr/bin/env python
import os
import sys
import django

# Setup Django
sys.path.append(os.path.dirname(os.path.abspath(__file__)))
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
django.setup()

import qrcode
from apps.equipment.models import Equipment

# Create directory
os.makedirs('qrcodes', exist_ok=True)
base_url = 'http://1116zzfn62934.vicp.fun:19876'

equipments = Equipment.objects.all()

print(f'Generating QR codes for {equipments.count()} devices...\n')

for equipment in equipments:
    qr_data = f'equipment:{equipment.id}:{equipment.qr_code}'
    # 指向Django的移动验证页面（Django模板，无导航栏）
    mobile_verify_url = f'{base_url}/mobile-verify/?qr_data={qr_data}'

    qr = qrcode.QRCode(version=1, box_size=10, border=5)
    qr.add_data(mobile_verify_url)
    qr.make(fit=True)

    filename = f'equipment_{equipment.id}.png'
    filepath = os.path.join('qrcodes', filename)
    img = qr.make_image(fill_color='black', back_color='white')
    img.save(filepath)

    print(f'Device {equipment.id}: {equipment.name}')
    print(f'  File: {filename}')
    print(f'  URL: {mobile_verify_url}')
    print()

print(f'Total {Equipment.objects.count()} QR codes generated!')
print('\n二维码指向Django模板页面（无左侧导航栏）')
