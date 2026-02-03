"""
Ponto de entrada principal do Nexus Launcher
"""

import sys
from pathlib import Path

# Adicionar diretório raiz ao path
sys.path.insert(0, str(Path(__file__).parent))

from PySide6.QtWidgets import QApplication
from PySide6.QtCore import Qt

from ui.main_window import MainWindow
from ui.themes.theme_manager import theme_manager
from core.config import config


def main():
    """Função principal"""
    # Criar aplicação Qt
    app = QApplication(sys.argv)
    app.setApplicationName("Nexus Launcher")
    app.setOrganizationName("Nexus")
    
    # Aplicar tema
    theme_name = config.get('theme', 'vaporwave')
    theme_manager.set_theme(theme_name)
    theme_manager.apply_theme_to_app(app)
    
    # Criar e mostrar janela principal
    window = MainWindow()
    window.show()
    
    # Executar aplicação
    sys.exit(app.exec())


if __name__ == '__main__':
    main()