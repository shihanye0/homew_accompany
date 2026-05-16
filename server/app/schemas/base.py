"""
基础Schema配置

为所有Pydantic模型提供统一的配置
"""

from pydantic import BaseModel, ConfigDict
from datetime import datetime
from typing import Any


class BaseSchema(BaseModel):
    """
    基础Schema类，所有响应模型应继承此类
    
    提供统一的配置：
    - datetime字段序列化为UTC格式（带Z后缀）
    - 支持ORM模型转换
    """
    
    model_config = ConfigDict(
        from_attributes=True,
        json_encoders={
            datetime: lambda v: v.strftime('%Y-%m-%dT%H:%M:%SZ') if v else None
        }
    )
