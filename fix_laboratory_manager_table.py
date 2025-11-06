#!/usr/bin/env python
"""
修复 laboratory_manager 中间表缺失的问题

问题：数据库中 laboratory 表使用 ForeignKey (manager_id) 存储管理员，
但 Django 模型使用 ManyToManyField，导致中间表 laboratory_manager 不存在。

解决：创建 laboratory_manager 中间表，迁移现有数据，删除 manager_id 字段。
"""
import sqlite3
import sys
import os

# 添加 Django 项目路径
sys.path.insert(0, '/e/AAAAAAA/programm/Control_System')
os.environ.setdefault('DJANGO_SETTINGS_MODULE', 'lab_system.settings')

import django
django.setup()

def fix_laboratory_manager_table():
    """修复 laboratory_manager 表"""
    db_path = '/e/AAAAAAA/programm/Control_System/lab_equipment.db'
    conn = sqlite3.connect(db_path)
    cursor = conn.cursor()

    try:
        print("开始修复 laboratory_manager 表...")

        # 1. 检查是否已存在中间表
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='laboratory_manager';")
        if cursor.fetchone():
            print("laboratory_manager 表已存在，跳过创建。")
            return

        # 2. 查看现有数据
        print("\n检查现有数据...")
        cursor.execute("SELECT id, name, manager_id FROM laboratory WHERE manager_id IS NOT NULL;")
        existing_data = cursor.fetchall()

        if existing_data:
            print(f"发现 {len(existing_data)} 条记录有管理员：")
            for lab_id, lab_name, manager_id in existing_data:
                print(f"  - 实验室: {lab_name} (ID: {lab_id}), 管理员用户ID: {manager_id}")
        else:
            print("没有发现现有数据。")

        # 3. 创建 laboratory_manager 中间表
        print("\n创建 laboratory_manager 中间表...")
        cursor.execute('''
            CREATE TABLE laboratory_manager (
                id INTEGER PRIMARY KEY AUTOINCREMENT,
                laboratory_id BIGINT NOT NULL REFERENCES laboratory (id) DEFERRABLE INITIALLY DEFERRED,
                user_id BIGINT NOT NULL REFERENCES auth_user_extended (id) DEFERRABLE INITIALLY DEFERRED
            );
        ''')

        # 4. 创建唯一索引
        print("创建索引...")
        cursor.execute('''
            CREATE UNIQUE INDEX laboratory_manager_laboratory_id_user_id_59f2003e_uniq
            ON laboratory_manager (laboratory_id, user_id);
        ''')
        cursor.execute('''
            CREATE INDEX laboratory_manager_laboratory_id_587f5b28
            ON laboratory_manager (laboratory_id);
        ''')
        cursor.execute('''
            CREATE INDEX laboratory_manager_user_id_cc270637
            ON laboratory_manager (user_id);
        ''')

        # 5. 迁移现有数据
        if existing_data:
            print("\n迁移现有数据到中间表...")
            for lab_id, lab_name, manager_id in existing_data:
                cursor.execute('''
                    INSERT INTO laboratory_manager (laboratory_id, user_id)
                    VALUES (?, ?);
                ''', (lab_id, manager_id))
                print(f"  - 已迁移: 实验室 {lab_name} (ID: {lab_id}) <- 管理员用户 {manager_id}")

        # 6. 删除 manager_id 字段
        print("\n删除 laboratory 表的 manager_id 字段...")
        # SQLite 不支持直接删除列，我们需要重建表
        cursor.execute('''
            CREATE TABLE new_laboratory AS
            SELECT id, name, lab_type, location, capacity, is_open_lab, is_active, description, created_at
            FROM laboratory;
        ''')
        cursor.execute('DROP TABLE laboratory;')
        cursor.execute('ALTER TABLE new_laboratory RENAME TO laboratory;')

        # 7. 重新创建主键索引
        cursor.execute('CREATE UNIQUE INDEX laboratory_id_8f7e0f67_pk ON laboratory (id);')

        # 提交事务
        conn.commit()
        print("\n✅ 修复完成！")

        # 8. 验证结果
        print("\n验证结果...")
        cursor.execute("SELECT name FROM sqlite_master WHERE type='table' AND name='laboratory_manager';")
        if cursor.fetchone():
            print("✅ laboratory_manager 表已创建")
        else:
            print("❌ laboratory_manager 表创建失败")

        cursor.execute("SELECT COUNT(*) FROM laboratory_manager;")
        count = cursor.fetchone()[0]
        print(f"✅ laboratory_manager 表中有 {count} 条记录")

        cursor.execute("SELECT COUNT(*) FROM laboratory;")
        count = cursor.fetchone()[0]
        print(f"✅ laboratory 表中有 {count} 条记录")

        # 验证 laboratory 表没有 manager_id 字段
        cursor.execute("PRAGMA table_info(laboratory);")
        columns = [row[1] for row in cursor.fetchall()]
        if 'manager_id' in columns:
            print("⚠️  warning: laboratory 表中仍有 manager_id 字段")
        else:
            print("✅ laboratory 表中的 manager_id 字段已删除")

    except Exception as e:
        print(f"\n❌ 错误: {e}")
        conn.rollback()
        raise
    finally:
        conn.close()

if __name__ == '__main__':
    fix_laboratory_manager_table()
