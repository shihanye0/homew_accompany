"""Animation configuration types and defaults."""

from dataclasses import dataclass
from enum import Enum
from typing import Optional


class AnimationType(Enum):
    """Animation types supported by the animation manager."""
    FADE = "fade"
    SLIDE = "slide"
    SCALE = "scale"


@dataclass
class AnimationConfig:
    """Configuration for animations.
    
    Attributes:
        duration: Animation duration in milliseconds
        easing: Easing curve name (e.g., "OutCubic", "InOutQuad")
        start_value: Optional start value for animation
        end_value: Optional end value for animation
    """
    duration: int = 300
    easing: str = "OutCubic"
    start_value: Optional[float] = None
    end_value: Optional[float] = None


# Default configurations for each animation type
DEFAULT_CONFIGS = {
    AnimationType.FADE: AnimationConfig(
        duration=300,
        easing="OutCubic"
    ),
    AnimationType.SLIDE: AnimationConfig(
        duration=400,
        easing="OutQuart"
    ),
    AnimationType.SCALE: AnimationConfig(
        duration=200,
        easing="OutBack"
    ),
}
