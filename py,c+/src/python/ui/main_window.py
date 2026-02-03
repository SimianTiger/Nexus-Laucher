"""
Janela principal do Nexus Launcher
Gerencia navegação entre visualizações e layout geral
"""

from PySide6.QtWidgets import (QMainWindow, QWidget, QHBoxLayout, QVBoxLayout,
                               QPushButton, QStackedWidget, QFrame, QLabel,
                               QButtonGroup, QStatusBar)
from PySide6.QtCore import Qt, QTimer
from PySide6.QtGui import QIcon

from .library_view import LibraryView
from .game_detail_view import GameDetailView
from .settings_view import SettingsView
from .profile_view import ProfileView
from core.config import config
from core.game_manager import game_manager


class MainWindow(QMainWindow):
    """Janela principal da aplicação"""
    
    def __init__(self):
        super().__init__()
        self.setWindowTitle("Nexus Launcher")
        
        # Restaurar tamanho da janela
        width = config.get('window.width', 1280)
        height = config.get('window.height', 720)
        self.resize(width, height)
        
        if config.get('window.maximized', False):
            self.showMaximized()
        
        self.sidebar_buttons = []
        self._setup_ui()
        self._setup_statusbar()
        
        # Auto-scan se configurado
        if config.get('auto_scan_on_startup', False):
            QTimer.singleShot(1000, self._auto_scan)
    
    def _setup_ui(self):
        """Configura interface"""
        # Widget central
        central = QWidget()
        self.setCentralWidget(central)
        
        # Layout horizontal principal
        main_layout = QHBoxLayout(central)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # Sidebar
        sidebar = self._create_sidebar()
        main_layout.addWidget(sidebar)
        
        # Área de conteúdo
        content_layout = QVBoxLayout()
        content_layout.setContentsMargins(0, 0, 0, 0)
        
        # Stacked widget para trocar entre views
        self.content_stack = QStackedWidget()
        content_layout.addWidget(self.content_stack)
        
        main_layout.addLayout(content_layout, 1)
        
        # Criar visualizações
        self.library_view = LibraryView()
        self.game_detail_view = GameDetailView()
        self.settings_view = SettingsView()
        self.profile_view = ProfileView()
        
        # Conectar sinais
        self.library_view.game_selected.connect(self._show_game_details)
        self.game_detail_view.back_clicked.connect(self._show_library)
        self.settings_view.theme_changed.connect(self._on_theme_changed)
        
        # Adicionar views ao stack
        self.content_stack.addWidget(self.library_view)
        self.content_stack.addWidget(self.game_detail_view)
        self.content_stack.addWidget(self.settings_view)
        self.content_stack.addWidget(self.profile_view)
        
        # Passar referência da detail_view para library_view
        self.library_view.detail_view = self.game_detail_view
    
    def _create_sidebar(self) -> QFrame:
        """Cria barra lateral de navegação"""
        sidebar = QFrame()
        sidebar.setObjectName("sidebar")
        sidebar.setFixedWidth(240)
        
        layout = QVBoxLayout(sidebar)
        layout.setContentsMargins(0, 20, 0, 20)
        layout.setSpacing(0)
        
        # Logo/Título
        title = QLabel("NEXUS")
        title.setObjectName("titleLabel")
        title.setAlignment(Qt.AlignmentFlag.AlignCenter)
        title.setStyleSheet("margin: 20px 0; font-size: 32pt;")
        layout.addWidget(title)
        
        subtitle = QLabel("Game Launcher")
        subtitle.setAlignment(Qt.AlignmentFlag.AlignCenter)
        subtitle.setStyleSheet("color: #888; margin-bottom: 40px; font-size: 10pt;")
        layout.addWidget(subtitle)
        
        # Grupo de botões para navegação exclusiva
        button_group = QButtonGroup(self)
        button_group.setExclusive(True)
        
        # Botões de navegação
        btn_library = QPushButton("📚  Biblioteca")
        btn_library.setObjectName("sidebarButton")
        btn_library.setCheckable(True)
        btn_library.setChecked(True)
        btn_library.clicked.connect(lambda: self._navigate_to(0))
        button_group.addButton(btn_library)
        self.sidebar_buttons.append(btn_library)
        layout.addWidget(btn_library)
        
        btn_profile = QPushButton("👤  Perfil")
        btn_profile.setObjectName("sidebarButton")
        btn_profile.setCheckable(True)
        btn_profile.clicked.connect(lambda: self._navigate_to(3))
        button_group.addButton(btn_profile)
        self.sidebar_buttons.append(btn_profile)
        layout.addWidget(btn_profile)
        
        btn_settings = QPushButton("⚙️  Configurações")
        btn_settings.setObjectName("sidebarButton")
        btn_settings.setCheckable(True)
        btn_settings.clicked.connect(lambda: self._navigate_to(2))
        button_group.addButton(btn_settings)
        self.sidebar_buttons.append(btn_settings)
        layout.addWidget(btn_settings)
        
        layout.addStretch()
        
        # Informações na parte inferior
        version_label = QLabel("v1.0.0")
        version_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        version_label.setStyleSheet("color: #555; font-size: 8pt; margin-top: 20px;")
        layout.addWidget(version_label)
        
        return sidebar
    
    def _setup_statusbar(self):
        """Configura barra de status"""
        self.statusbar = QStatusBar()
        self.setStatusBar(self.statusbar)
        
        # Mensagem inicial
        self._update_statusbar()
    
    def _update_statusbar(self):
        """Atualiza informações na barra de status"""
        games_count = len(game_manager.get_all_games())
        self.statusbar.showMessage(f"Total de jogos: {games_count}")
    
    def _navigate_to(self, index: int):
        """Navega para uma visualização específica"""
        self.content_stack.setCurrentIndex(index)
        self._update_statusbar()
    
    def _show_game_details(self, game_id: int):
        """Mostra detalhes de um jogo"""
        self.content_stack.setCurrentIndex(1)  # GameDetailView
    
    def _show_library(self):
        """Volta para a biblioteca"""
        self.content_stack.setCurrentIndex(0)
        self.sidebar_buttons[0].setChecked(True)
        self.library_view.refresh()
    
    def _on_theme_changed(self, theme_name: str):
        """Handler quando tema é alterado"""
        self.statusbar.showMessage(f"Tema alterado para: {theme_name.title()}", 3000)
        
        # Atualizar view de perfil que tem estilos inline
        if hasattr(self.profile_view, 'update_theme'):
            self.profile_view.update_theme()
    
    def _auto_scan(self):
        """Executa scan automático no startup"""
        import asyncio
        
        folders = config.get('scan_folders', [])
        
        if folders:
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            added = loop.run_until_complete(
                game_manager.scan_and_add_games(folders)
            )
            
            loop.close()
            
            if added > 0:
                self.statusbar.showMessage(
                    f"Scan automático: {added} novo(s) jogo(s) encontrado(s)!",
                    5000
                )
                self.library_view.refresh()
    
    def closeEvent(self, event):
        """Evento de fechamento da janela"""
        # Salvar estado da janela
        config.set('window.width', self.width())
        config.set('window.height', self.height())
        config.set('window.maximized', self.isMaximized())
        
        event.accept()