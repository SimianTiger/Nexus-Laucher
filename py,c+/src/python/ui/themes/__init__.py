"""
Módulo de temas visuais
"""

from .theme_manager import theme_manager, ThemeManager
from .vaporwave import VaporwaveTheme
from .kuronami import KuronamiTheme

__all__ = [
    'theme_manager',
    'ThemeManager',
    'VaporwaveTheme',
    'KuronamiTheme'
]