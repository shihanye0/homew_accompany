"""
数据备份与恢复模块
"""

import shutil
import zipfile
from pathlib import Path
from datetime import datetime
from typing import Optional, List, Dict, Any
import json

from data.local_db import DatabaseManager
from utils.paths import get_data_dir, get_database_file


class DataBackup:
    """数据备份管理器"""
    
    def __init__(self, db_manager: Optional[DatabaseManager] = None):
        """
        初始化备份管理器
        
        Args:
            db_manager: 数据库管理器实例
        """
        self.db = db_manager or DatabaseManager()
        self.backup_dir = get_data_dir() / "backups"
        self.backup_dir.mkdir(exist_ok=True)
    
    def create_backup(self, user_id: int, backup_type: str = 'manual',
                     description: str = '') -> Optional[str]:
        """
        创建数据备份
        
        Args:
            user_id: 用户ID
            backup_type: 备份类型 (manual/auto)
            description: 备份描述
            
        Returns:
            备份文件路径，失败返回None
        """
        try:
            # 生成备份文件名
            timestamp = datetime.now().strftime('%Y%m%d_%H%M%S')
            backup_name = f"backup_{user_id}_{timestamp}.zip"
            backup_path = self.backup_dir / backup_name
            
            # 获取数据库文件路径
            db_file = Path(self.db.db_path)
            
            if not db_file.exists():
                print(f"✗ 数据库文件不存在: {db_file}")
                return None
            
            # 创建ZIP备份
            with zipfile.ZipFile(backup_path, 'w', zipfile.ZIP_DEFLATED) as zipf:
                # 添加数据库文件
                zipf.write(db_file, 'homework_accompany.db')
                
                # 添加备份元数据
                metadata = {
                    'user_id': user_id,
                    'backup_type': backup_type,
                    'description': description,
                    'backup_time': datetime.now().isoformat(),
                    'db_size': db_file.stat().st_size
                }
                zipf.writestr('metadata.json', json.dumps(metadata, ensure_ascii=False, indent=2))
            
            # 记录备份到数据库
            file_size = backup_path.stat().st_size
            self._record_backup(user_id, backup_type, str(backup_path), 
                              file_size, datetime.now())
            
            print(f"✓ 备份创建成功: {backup_path}")
            print(f"  - 文件大小: {file_size / 1024:.2f} KB")
            return str(backup_path)
            
        except Exception as e:
            print(f"✗ 创建备份失败: {e}")
            import traceback
            traceback.print_exc()
            return None
    
    def restore_backup(self, backup_path: str, user_id: int) -> bool:
        """
        恢复数据备份
        
        Args:
            backup_path: 备份文件路径
            user_id: 用户ID
            
        Returns:
            是否成功
        """
        try:
            backup_file = Path(backup_path)
            
            if not backup_file.exists():
                print(f"✗ 备份文件不存在: {backup_path}")
                return False
            
            # 验证备份文件
            if not zipfile.is_zipfile(backup_file):
                print(f"✗ 无效的备份文件")
                return False
            
            # 创建当前数据库的临时备份
            db_file = Path(self.db.db_path)
            temp_backup = db_file.parent / f"{db_file.name}.temp"
            if db_file.exists():
                shutil.copy2(db_file, temp_backup)
            
            try:
                # 关闭当前数据库连接
                self.db.close()
                
                # 解压备份文件
                with zipfile.ZipFile(backup_file, 'r') as zipf:
                    # 读取元数据
                    metadata_str = zipf.read('metadata.json').decode('utf-8')
                    metadata = json.loads(metadata_str)
                    
                    # 验证用户ID
                    if metadata['user_id'] != user_id:
                        print(f"✗ 备份文件用户ID不匹配")
                        return False
                    
                    # 提取数据库文件
                    zipf.extract('homework_accompany.db', db_file.parent)
                    extracted_db = db_file.parent / 'homework_accompany.db'
                    
                    # 移动到正确位置
                    if extracted_db != db_file:
                        if db_file.exists():
                            db_file.unlink()
                        extracted_db.rename(db_file)
                
                # 重新连接数据库
                self.db = DatabaseManager(str(db_file))
                
                # 删除临时备份
                if temp_backup.exists():
                    temp_backup.unlink()
                
                print(f"✓ 数据恢复成功")
                print(f"  - 备份时间: {metadata['backup_time']}")
                print(f"  - 备份描述: {metadata.get('description', '无')}")
                return True
                
            except Exception as e:
                # 恢复失败，还原临时备份
                if temp_backup.exists():
                    shutil.copy2(temp_backup, db_file)
                    temp_backup.unlink()
                raise e
                
        except Exception as e:
            print(f"✗ 恢复备份失败: {e}")
            import traceback
            traceback.print_exc()
            return False
    
    def list_backups(self, user_id: Optional[int] = None) -> List[Dict[str, Any]]:
        """
        列出所有备份
        
        Args:
            user_id: 用户ID，None表示列出所有用户的备份
            
        Returns:
            备份列表
        """
        try:
            cursor = self.db.conn.cursor()
            
            if user_id:
                cursor.execute("""
                    SELECT * FROM backup_records
                    WHERE user_id = ?
                    ORDER BY backup_date DESC
                """, (user_id,))
            else:
                cursor.execute("""
                    SELECT * FROM backup_records
                    ORDER BY backup_date DESC
                """)
            
            backups = [dict(row) for row in cursor.fetchall()]
            
            # 验证备份文件是否存在
            for backup in backups:
                backup_path = Path(backup['backup_path'])
                backup['exists'] = backup_path.exists()
                if backup['exists']:
                    backup['file_size_mb'] = backup_path.stat().st_size / (1024 * 1024)
            
            return backups
            
        except Exception as e:
            print(f"✗ 列出备份失败: {e}")
            return []
    
    def delete_backup(self, backup_id: int) -> bool:
        """
        删除备份
        
        Args:
            backup_id: 备份记录ID
            
        Returns:
            是否成功
        """
        try:
            cursor = self.db.conn.cursor()
            
            # 获取备份信息
            cursor.execute("""
                SELECT backup_path FROM backup_records
                WHERE id = ?
            """, (backup_id,))
            
            row = cursor.fetchone()
            if not row:
                print(f"✗ 备份记录不存在: {backup_id}")
                return False
            
            backup_path = Path(row['backup_path'])
            
            # 删除备份文件
            if backup_path.exists():
                backup_path.unlink()
            
            # 删除数据库记录
            cursor.execute("""
                DELETE FROM backup_records
                WHERE id = ?
            """, (backup_id,))
            self.db.conn.commit()
            
            print(f"✓ 备份删除成功: {backup_id}")
            return True
            
        except Exception as e:
            print(f"✗ 删除备份失败: {e}")
            return False
    
    def get_backup_info(self, backup_path: str) -> Optional[Dict[str, Any]]:
        """
        获取备份文件信息
        
        Args:
            backup_path: 备份文件路径
            
        Returns:
            备份信息字典
        """
        try:
            backup_file = Path(backup_path)
            
            if not backup_file.exists():
                return None
            
            # 读取元数据
            with zipfile.ZipFile(backup_file, 'r') as zipf:
                metadata_str = zipf.read('metadata.json').decode('utf-8')
                metadata = json.loads(metadata_str)
            
            # 添加文件信息
            metadata['file_path'] = str(backup_file)
            metadata['file_size'] = backup_file.stat().st_size
            metadata['file_size_mb'] = backup_file.stat().st_size / (1024 * 1024)
            
            return metadata
            
        except Exception as e:
            print(f"✗ 获取备份信息失败: {e}")
            return None
    
    def auto_backup(self, user_id: int, max_backups: int = 7) -> bool:
        """
        自动备份（保留最近N个备份）
        
        Args:
            user_id: 用户ID
            max_backups: 最大保留备份数
            
        Returns:
            是否成功
        """
        try:
            # 创建新备份
            backup_path = self.create_backup(user_id, 'auto', '自动备份')
            
            if not backup_path:
                return False
            
            # 清理旧备份
            backups = self.list_backups(user_id)
            auto_backups = [b for b in backups if b['backup_type'] == 'auto']
            
            if len(auto_backups) > max_backups:
                # 删除最旧的备份
                old_backups = sorted(auto_backups, key=lambda x: x['backup_date'])[:-max_backups]
                for backup in old_backups:
                    self.delete_backup(backup['id'])
                    print(f"✓ 清理旧备份: {backup['backup_path']}")
            
            return True
            
        except Exception as e:
            print(f"✗ 自动备份失败: {e}")
            return False
    
    def _record_backup(self, user_id: int, backup_type: str, backup_path: str,
                      file_size: int, backup_date: datetime):
        """
        记录备份到数据库
        
        Args:
            user_id: 用户ID
            backup_type: 备份类型
            backup_path: 备份路径
            file_size: 文件大小
            backup_date: 备份日期
        """
        try:
            cursor = self.db.conn.cursor()
            cursor.execute("""
                INSERT INTO backup_records
                (user_id, backup_type, backup_path, file_size, backup_date, status)
                VALUES (?, ?, ?, ?, ?, 'success')
            """, (user_id, backup_type, backup_path, file_size, backup_date))
            self.db.conn.commit()
        except Exception as e:
            print(f"✗ 记录备份失败: {e}")

