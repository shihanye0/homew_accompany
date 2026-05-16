"""
创建父母-孩子关联表和消息表
"""

import sys
sys.path.insert(0, '.')

from app.database import engine, Base
from app.models.parent_child import ParentChild
from app.models.message import Message

def create_tables():
    """创建新表"""
    print("正在创建父母-孩子关联表和消息表...")
    
    # 创建表
    Base.metadata.create_all(bind=engine, tables=[
        ParentChild.__table__,
        Message.__table__
    ])
    
    print("✓ 表创建成功！")
    print("  - parent_child: 父母-孩子关联")
    print("  - messages: 消息记录")

if __name__ == "__main__":
    create_tables()
