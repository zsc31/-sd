#!/usr/bin/env python
"""Django管理脚本"""
import os
import sys

if __name__ == '__main__':
    os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')
    try:
        from django.core.management import execute_from_command_line
    except ImportError as exc:
        raise ImportError("无法导入Django") from exc
    execute_from_command_line(sys.argv)