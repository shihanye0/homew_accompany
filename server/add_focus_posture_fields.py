#!/usr/bin/env python3
"""
添加专注度和姿态统计字段到sessions表
MySQL 5.5兼容版本 - 不使用IF NOT EXISTS语法
"""

import sys
import os

# 添加项目根目录到路径
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

from sqlalchemy import create_engine, text, inspect
from app.config import settings

def column_exists(conn, table_name, column_name):
    """检查列是否存在"""
    inspector = inspect(conn)
    columns = [col['name'] for col in inspector.get_columns(table_name)]
    return column_name in columns

def add_fields():
    """添加新字段到study_sessions表"""
    engine = create_engine(settings.DATABASE_URL)
    
    # 定义要添加的字段
    fields_to_add = [
        {
            'name': 'realtime_focus',
            'sql': 'ALTER TABLE study_sessions ADD COLUMN realtime_focus FLOAT DEFAULT 0.0',
            'description': '实时专注度(1分钟)'
        },
        {
            'name': 'posture_stats',
            'sql': "ALTER TABLE study_sessions ADD COLUMN posture_stats TEXT",
            'description': '姿态统计(JSON)'
        },
        {
            'name': 'focus_trend',
            'sql': "ALTER TABLE study_sessions ADD COLUMN focus_trend TEXT",
            'description': '专注度趋势(JSON)'
        }
    ]
    
    with engine.connect() as conn:
        success_count = 0
        skip_count = 0
        
        for field in fields_to_add:
            field_name = field['name']
            field_sql = field['sql']
            field_desc = field['description']
            
            try:
                # 检查字段是否已存在
                if column_exists(conn, 'study_sessions', field_name):
                    print(f"⊙ {field_name}字段已存在,跳过 - {field_desc}")
                    skip_count += 1
                    continue
                
                # 添加字段
                print(f"添加{field_name}字段... - {field_desc}")
                conn.execute(text(field_sql))
                conn.commit()
                print(f"✓ {field_name}字段添加成功")
                success_count += 1
                
            except Exception as e:
                print(f"✗ 添加{field_name}字段失败: {e}")
                conn.rollback()
                # 继续尝试添加其他字段
                continue
        
        print("\n" + "=" * 60)
        print(f"迁移完成: 成功添加{success_count}个字段, 跳过{skip_count}个已存在字段")
        print("=" * 60)
        
        return success_count > 0 or skip_count == len(fields_to_add)

if __name__ == "__main__":
    print("=" * 60)
    print("添加专注度和姿态统计字段到study_sessions表")
    print("MySQL 5.5兼容版本")
    print("=" * 60)
    print()
    
    if add_fields():
        print("\n✓ 迁移成功完成!")
        sys.exit(0)
    else:
        print("\n✗ 迁移失败!")
        sys.exit(1)
