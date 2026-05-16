"""
测试统计窗口
"""

import sys
import os

# 添加路径
sys.path.insert(0, os.path.join(os.path.dirname(__file__), 'src'))

from PyQt6.QtWidgets import QApplication
from ui.statistics_window import StatisticsWindow


def main():
    """主函数"""
    app = QApplication(sys.argv)
    
    # 测试用户信息
    user_info = {
        'id': 1,
        'username': 'test_user',
        'real_name': '测试学生'
    }
    
    # 创建统计窗口
    window = StatisticsWindow(user_info)
    window.show()
    
    sys.exit(app.exec())


if __name__ == '__main__':
    main()
