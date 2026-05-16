"""
添加性能优化索引

为study_sessions, daily_statistics表添加复合索引
"""

import sys
from sqlalchemy import Index, inspect, text
from app.database import engine, Base
from app.models.session import StudySession
from app.models.statistics import DailyStatistics
from app.config import settings

def add_indexes():
    """添加性能优化索引"""

    print("=" * 60)
    print("添加性能优化索引")
    print("=" * 60)

    inspector = inspect(engine)

    # 检查并添加study_sessions表的索引
    print("\n检查study_sessions表索引...")
    existing_indexes = [idx['name'] for idx in inspector.get_indexes('study_sessions')]

    indexes_to_add = [
        ('idx_user_start_time', ['user_id', 'start_time']),
        ('idx_user_end_time', ['user_id', 'end_time']),
        ('idx_user_status', ['user_id', 'status'])
    ]

    for idx_name, columns in indexes_to_add:
        if idx_name not in existing_indexes:
            print(f"  添加索引: {idx_name} on {columns}")
            try:
                with engine.connect() as conn:
                    sql = f"CREATE INDEX {idx_name} ON study_sessions ({', '.join(columns)})"
                    conn.execute(text(sql))
                    conn.commit()
                print(f"  ✓ 索引 {idx_name} 创建成功")
            except Exception as e:
                print(f"  ✗ 索引 {idx_name} 创建失败: {e}")
        else:
            print(f"  ✓ 索引 {idx_name} 已存在")

    # 检查并添加daily_statistics表的索引
    print("\n检查daily_statistics表索引...")
    existing_indexes = [idx['name'] for idx in inspector.get_indexes('daily_statistics')]

    if 'idx_user_date' not in existing_indexes:
        print("  添加索引: idx_user_date on ['user_id', 'date']")
        try:
            with engine.connect() as conn:
                conn.execute(text("CREATE INDEX idx_user_date ON daily_statistics (user_id, date)"))
                conn.commit()
            print("  ✓ 索引 idx_user_date 创建成功")
        except Exception as e:
            print(f"  ✗ 索引 idx_user_date 创建失败: {e}")
    else:
        print("  ✓ 索引 idx_user_date 已存在")

    print("\n" + "=" * 60)
    print("索引添加完成!")
    print("=" * 60)

    # 显示所有表的索引
    print("\n当前数据库索引:")
    for table_name in ['study_sessions', 'daily_statistics']:
        print(f"\n{table_name}:")
        indexes = inspector.get_indexes(table_name)
        for idx in indexes:
            print(f"  - {idx['name']}: {idx['column_names']}")

if __name__ == "__main__":
    try:
        add_indexes()
    except Exception as e:
        print(f"\n错误: {e}")
        sys.exit(1)
