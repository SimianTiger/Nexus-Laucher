"""
Gerenciador de temas visuais do launcher
Suporta múltiplos temas e troca dinâmica
"""

from typing import Dict
from PySide6.QtGui import QPalette, QColor
from PySide6.QtCore import Qt

from .vaporwave import VaporwaveTheme
from .kuronami import KuronamiTheme


class ThemeManager:
    """Gerencia temas da aplicação"""
    
    def __init__(self):
        self.themes = {
            'vaporwave': VaporwaveTheme(),
            'kuronami': KuronamiTheme()
        }
        self.current_theme_name = 'vaporwave'
    
    def get_current_theme(self):
        """Retorna tema atual"""
        return self.themes.get(self.current_theme_name)
    
    def set_theme(self, theme_name: str) -> bool:
        """
        Define tema ativo
        
        Returns:
            True se tema foi alterado, False se tema não existe
        """
        if theme_name in self.themes:
            self.current_theme_name = theme_name
            return True
        return False
    
    def get_available_themes(self) -> list:
        """Retorna lista de temas disponíveis"""
        return list(self.themes.keys())
    
    def apply_theme_to_app(self, app):
        """Aplica tema atual à aplicação Qt"""
        theme = self.get_current_theme()
        app.setStyleSheet(theme.get_stylesheet())
        
        # Definir paleta de cores
        palette = theme.get_palette()
        if palette:
            app.setPalette(palette)


# Instância global
theme_manager = ThemeManager()