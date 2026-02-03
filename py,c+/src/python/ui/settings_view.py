"""
Visualização de configurações do launcher
Temas, pastas de scan, credenciais API, preferências
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton, QLineEdit, QComboBox, QFrame,
                               QFileDialog, QListWidget, QMessageBox,
                               QScrollArea, QGroupBox, QCheckBox)
from PySide6.QtCore import Qt, Signal
import asyncio

from core.config import config
from core.game_manager import game_manager
from .themes.theme_manager import theme_manager


class SettingsView(QWidget):
    """Visualização de configurações"""
    
    theme_changed = Signal(str)  # Sinal quando tema é alterado
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._load_settings()
    
    def _setup_ui(self):
        """Configura interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(25)
        
        # Título
        title = QLabel("⚙️ Configurações")
        title.setObjectName("titleLabel")
        layout.addWidget(title)
        
        # Área de scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        content = QWidget()
        content_layout = QVBoxLayout(content)
        content_layout.setSpacing(20)
        
        # ==================== APARÊNCIA ====================
        appearance_group = QGroupBox("🎨 Aparência")
        appearance_group.setStyleSheet("QGroupBox { font-size: 12pt; font-weight: bold; }")
        appearance_layout = QVBoxLayout(appearance_group)
        
        # Seletor de tema
        theme_layout = QHBoxLayout()
        theme_label = QLabel("Tema:")
        theme_label.setMinimumWidth(150)
        theme_layout.addWidget(theme_label)
        
        self.theme_combo = QComboBox()
        self.theme_combo.addItems(["Vaporwave", "Kuronami"])
        self.theme_combo.currentTextChanged.connect(self._change_theme)
        theme_layout.addWidget(self.theme_combo)
        theme_layout.addStretch()
        
        appearance_layout.addLayout(theme_layout)
        content_layout.addWidget(appearance_group)
        
        # ==================== BIBLIOTECA ====================
        library_group = QGroupBox("📚 Biblioteca")
        library_group.setStyleSheet("QGroupBox { font-size: 12pt; font-weight: bold; }")
        library_layout = QVBoxLayout(library_group)
        
        # Pastas de scan
        folders_label = QLabel("Pastas para Escanear:")
        folders_label.setStyleSheet("font-weight: bold; margin-top: 10px;")
        library_layout.addWidget(folders_label)
        
        self.folders_list = QListWidget()
        self.folders_list.setMaximumHeight(150)
        library_layout.addWidget(self.folders_list)
        
        folders_buttons = QHBoxLayout()
        add_folder_btn = QPushButton("➕ Adicionar Pasta")
        add_folder_btn.clicked.connect(self._add_scan_folder)
        folders_buttons.addWidget(add_folder_btn)
        
        remove_folder_btn = QPushButton("➖ Remover Selecionada")
        remove_folder_btn.clicked.connect(self._remove_scan_folder)
        folders_buttons.addWidget(remove_folder_btn)
        folders_buttons.addStretch()
        
        library_layout.addLayout(folders_buttons)
        
        # Auto scan
        self.auto_scan_check = QCheckBox("Escanear automaticamente ao iniciar")
        library_layout.addWidget(self.auto_scan_check)
        
        # Colunas da grade
        columns_layout = QHBoxLayout()
        columns_label = QLabel("Colunas na Grade:")
        columns_label.setMinimumWidth(150)
        columns_layout.addWidget(columns_label)
        
        self.columns_combo = QComboBox()
        self.columns_combo.addItems(["3", "4", "5", "6"])
        columns_layout.addWidget(self.columns_combo)
        columns_layout.addStretch()
        
        library_layout.addLayout(columns_layout)
        content_layout.addWidget(library_group)
        
        # ==================== API IGDB ====================
        api_group = QGroupBox("🔑 API do IGDB")
        api_group.setStyleSheet("QGroupBox { font-size: 12pt; font-weight: bold; }")
        api_layout = QVBoxLayout(api_group)
        
        api_info = QLabel(
            "Para buscar metadados de jogos, configure suas credenciais do IGDB.\n"
            "Obtenha em: https://api.igdb.com/"
        )
        api_info.setStyleSheet("color: #888; font-size: 9pt;")
        api_info.setWordWrap(True)
        api_layout.addWidget(api_info)
        
        # Client ID
        client_id_layout = QHBoxLayout()
        client_id_label = QLabel("Client ID:")
        client_id_label.setMinimumWidth(150)
        client_id_layout.addWidget(client_id_label)
        
        self.client_id_input = QLineEdit()
        self.client_id_input.setPlaceholderText("Digite o Client ID")
        client_id_layout.addWidget(self.client_id_input)
        
        api_layout.addLayout(client_id_layout)
        
        # Client Secret
        client_secret_layout = QHBoxLayout()
        client_secret_label = QLabel("Client Secret:")
        client_secret_label.setMinimumWidth(150)
        client_secret_layout.addWidget(client_secret_label)
        
        self.client_secret_input = QLineEdit()
        self.client_secret_input.setPlaceholderText("Digite o Client Secret")
        self.client_secret_input.setEchoMode(QLineEdit.EchoMode.Password)
        client_secret_layout.addWidget(self.client_secret_input)
        
        api_layout.addLayout(client_secret_layout)
        
        # Botão de Sincronização Manual
        sync_btn = QPushButton("🔄 Baixar Metadados e Capas Agora")
        sync_btn.clicked.connect(self._sync_metadata)
        api_layout.addWidget(sync_btn)
        
        content_layout.addWidget(api_group)
        
        # ==================== BOTÕES DE AÇÃO ====================
        actions_layout = QHBoxLayout()
        actions_layout.addStretch()
        
        save_btn = QPushButton("💾 Salvar Configurações")
        save_btn.clicked.connect(self._save_settings)
        save_btn.setMinimumWidth(200)
        actions_layout.addWidget(save_btn)
        
        reset_btn = QPushButton("🔄 Restaurar Padrões")
        reset_btn.clicked.connect(self._reset_settings)
        actions_layout.addWidget(reset_btn)
        
        content_layout.addLayout(actions_layout)
        content_layout.addStretch()
        
        scroll.setWidget(content)
        layout.addWidget(scroll)
    
    def _load_settings(self):
        """Carrega configurações salvas"""
        # Tema
        theme = config.get('theme', 'vaporwave')
        if theme == 'vaporwave':
            self.theme_combo.setCurrentIndex(0)
        else:
            self.theme_combo.setCurrentIndex(1)
        
        # Pastas de scan
        folders = config.get('scan_folders', [])
        self.folders_list.clear()
        self.folders_list.addItems(folders)
        
        # Auto scan
        auto_scan = config.get('auto_scan_on_startup', True)
        self.auto_scan_check.setChecked(auto_scan)
        
        # Colunas
        columns = config.get('library.grid_columns', 4)
        self.columns_combo.setCurrentText(str(columns))
        
        # API credentials
        client_id = config.get('igdb_client_id', '')
        client_secret = config.get('igdb_client_secret', '')
        
        self.client_id_input.setText(client_id)
        self.client_secret_input.setText(client_secret)
    
    def _change_theme(self, theme_name: str):
        """Altera tema da aplicação"""
        theme_key = theme_name.lower()
        
        if theme_manager.set_theme(theme_key):
            # Aplicar tema
            from PySide6.QtWidgets import QApplication
            app = QApplication.instance()
            theme_manager.apply_theme_to_app(app)
            
            self.theme_changed.emit(theme_key)
    
    def _add_scan_folder(self):
        """Adiciona pasta para escanear"""
        folder = QFileDialog.getExistingDirectory(
            self,
            "Selecione Pasta para Escanear Jogos",
            ""
        )
        
        if folder:
            # Verificar se já existe
            items = [self.folders_list.item(i).text() for i in range(self.folders_list.count())]
            
            if folder not in items:
                self.folders_list.addItem(folder)
    
    def _remove_scan_folder(self):
        """Remove pasta selecionada"""
        current_item = self.folders_list.currentItem()
        
        if current_item:
            self.folders_list.takeItem(self.folders_list.row(current_item))
    
    def _save_settings(self):
        """Salva todas as configurações"""
        # Tema
        theme = self.theme_combo.currentText().lower()
        config.set('theme', theme)
        
        # Pastas
        folders = [self.folders_list.item(i).text() for i in range(self.folders_list.count())]
        config.set('scan_folders', folders)
        
        # Auto scan
        config.set('auto_scan_on_startup', self.auto_scan_check.isChecked())
        
        # Colunas
        config.set('library.grid_columns', int(self.columns_combo.currentText()))
        
        # API
        config.set('igdb_client_id', self.client_id_input.text())
        config.set('igdb_client_secret', self.client_secret_input.text())
        
        # Salvar no arquivo
        config.save_settings()
        
        QMessageBox.information(
            self,
            "Sucesso",
            "Configurações salvas com sucesso!"
        )
    
    def _reset_settings(self):
        """Restaura configurações padrão"""
        reply = QMessageBox.question(
            self,
            "Confirmar",
            "Deseja realmente restaurar as configurações padrão?",
            QMessageBox.StandardButton.Yes | QMessageBox.StandardButton.No
        )
        
        if reply == QMessageBox.StandardButton.Yes:
            config.settings = config.DEFAULT_SETTINGS.copy()
            config.save_settings()
            self._load_settings()
            
            QMessageBox.information(
                self,
                "Sucesso",
                "Configurações restauradas para os valores padrão!"
            )

    def _sync_metadata(self):
        """Sincroniza metadados manualmente"""
        # Salvar primeiro para garantir que as chaves estão atualizadas
        self._save_settings()
        
        client_id = config.get('igdb_client_id')
        client_secret = config.get('igdb_client_secret')
        
        if not client_id or not client_secret:
            QMessageBox.warning(self, "Erro", "Configure o Client ID e Secret primeiro!")
            return
            
        # Mostrar mensagem de início
        QMessageBox.information(self, "Sincronização", "O download de capas e dados começará agora.\nIsso pode levar alguns instantes.")
        
        try:
            games = game_manager.get_all_games()
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            count = 0
            for game in games:
                # Pequena pausa para não bloquear totalmente a UI se fossem muitos jogos
                # Mas aqui estamos bloqueando intencionalmente para simplificar
                success = loop.run_until_complete(game_manager.fetch_game_metadata(game.id))
                if success:
                    count += 1
            
            loop.close()
            
            QMessageBox.information(self, "Sucesso", f"Metadados atualizados para {count} jogos!")
        except Exception as e:
            QMessageBox.critical(self, "Erro", f"Erro ao sincronizar: {e}")