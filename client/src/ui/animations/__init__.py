"""Animation system for PyQt6 UI components."""

from .animation_config import AnimationType, AnimationConfig, DEFAULT_CONFIGS
from .animation_manager import AnimationManager

__all__ = [
    "AnimationType",
    "AnimationConfig",
    "DEFAULT_CONFIGS",
    "AnimationManager",
]
