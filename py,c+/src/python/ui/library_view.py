"""
Visualização da biblioteca de jogos
Grade de cards com todos os jogos disponíveis
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QScrollArea,
                               QGridLayout, QLabel, QPushButton, QFrame,
                               QLineEdit, QComboBox, QSizePolicy, QSpacerItem)
from PySide6.QtCore import Qt, Signal, QSize
from PySide6.QtGui import QPixmap, QPainter, QColor

from core.game_manager import game_manager
from core.config import config


class GameCard(QFrame):
    """Card individual de jogo na biblioteca"""
    
    clicked = Signal(int)  # Emite ID do jogo quando clicado
    
    def __init__(self, game, parent=None):
        super().__init__(parent)
        self.game = game
        self.setObjectName("gameCard")
        self.setCursor(Qt.CursorShape.PointingHandCursor)
        self.setFixedSize(220, 320)
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Configura interface do card"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(12, 12, 12, 12)
        layout.setSpacing(8)
        
        # Capa do jogo
        cover_label = QLabel()
        cover_label.setFixedSize(196, 260)
        cover_label.setScaledContents(True)
        cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        if self.game.cover_path:
            pixmap = QPixmap(self.game.cover_path)
            cover_label.setPixmap(pixmap)
        else:
            # Imagem placeholder
            cover_label.setStyleSheet("background-color: #333; border-radius: 8px;")
            cover_label.setText("Sem Capa")
            cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        layout.addWidget(cover_label)
        
        # Nome do jogo
        name_label = QLabel(self.game.name)
        name_label.setObjectName("gameTitle")
        name_label.setWordWrap(True)
        name_label.setMaximumHeight(40)
        name_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(name_label)
        
        layout.addStretch()
    
    def mousePressEvent(self, event):
        """Evento de clique no card"""
        if event.button() == Qt.MouseButton.LeftButton:
            self.clicked.emit(self.game.id)
        super().mousePressEvent(event)


class LibraryView(QWidget):
    """Visualização principal da biblioteca de jogos"""
    
    game_selected = Signal(int)  # Sinal quando jogo é selecionado
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.games = []
        self.filtered_games = []
        self.detail_view = None
        
        self._setup_ui()
        self._load_games()
    
    def _setup_ui(self):
        """Configura interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(30, 30, 30, 30)
        layout.setSpacing(20)
        
        # Header com título e controles
        header_layout = QHBoxLayout()
        
        title = QLabel("Biblioteca de Jogos")
        title.setObjectName("titleLabel")
        header_layout.addWidget(title)
        
        header_layout.addStretch()
        
        # Barra de pesquisa
        self.search_bar = QLineEdit()
        self.search_bar.setPlaceholderText("🔍 Pesquisar jogos...")
        self.search_bar.setFixedWidth(300)
        self.search_bar.textChanged.connect(self._filter_games)
        header_layout.addWidget(self.search_bar)
        
        # Ordenação
        self.sort_combo = QComboBox()
        self.sort_combo.addItems([
            "Nome (A-Z)",
            "Nome (Z-A)",
            "Mais Jogados",
            "Recentes",
            "Avaliação"
        ])
        self.sort_combo.setFixedWidth(150)
        self.sort_combo.currentIndexChanged.connect(self._sort_games)
        header_layout.addWidget(self.sort_combo)
        
        # Botão para escanear novos jogos
        scan_btn = QPushButton("➕ Escanear Jogos")
        scan_btn.clicked.connect(self._scan_for_games)
        header_layout.addWidget(scan_btn)
        
        layout.addLayout(header_layout)
        
        # Área de scroll para os cards
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        scroll.setVerticalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAsNeeded)
        
        # Container dos cards
        self.cards_container = QWidget()
        self.cards_layout = QGridLayout(self.cards_container)
        self.cards_layout.setSpacing(20)
        self.cards_layout.setContentsMargins(0, 0, 0, 0)
        
        scroll.setWidget(self.cards_container)
        layout.addWidget(scroll)
    
    def _load_games(self):
        """Carrega jogos do banco de dados"""
        self.games = game_manager.get_all_games()
        self.filtered_games = self.games.copy()
        self._update_cards()
    
    def _update_cards(self):
        """Atualiza visualização dos cards"""
        # Limpar cards existentes
        while self.cards_layout.count():
            item = self.cards_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        # Calcular número de colunas baseado no tamanho da janela
        columns = config.get('library.grid_columns', 4)
        
        # Adicionar cards
        for idx, game in enumerate(self.filtered_games):
            card = GameCard(game)
            card.clicked.connect(self._on_game_clicked)
            
            row = idx // columns
            col = idx % columns
            self.cards_layout.addWidget(card, row, col)
        
        # Adicionar espaçador no final
        self.cards_layout.addItem(
            QSpacerItem(0, 0, QSizePolicy.Policy.Expanding, QSizePolicy.Policy.Expanding),
            (len(self.filtered_games) // columns) + 1, 0
        )
    
    def _filter_games(self, text: str):
        """Filtra jogos baseado no texto de pesquisa"""
        if not text:
            self.filtered_games = self.games.copy()
        else:
            text_lower = text.lower()
            self.filtered_games = [
                game for game in self.games
                if text_lower in game.name.lower() or
                   (game.genre and text_lower in game.genre.lower()) or
                   (game.developer and text_lower in game.developer.lower())
            ]
        
        self._update_cards()
    
    def _sort_games(self, index: int):
        """Ordena jogos baseado na seleção"""
        if index == 0:  # Nome A-Z
            self.filtered_games.sort(key=lambda g: g.name.lower())
        elif index == 1:  # Nome Z-A
            self.filtered_games.sort(key=lambda g: g.name.lower(), reverse=True)
        elif index == 2:  # Mais jogados
            self.filtered_games.sort(key=lambda g: g.total_playtime_minutes or 0, reverse=True)
        elif index == 3:  # Recentes
            self.filtered_games.sort(key=lambda g: g.last_played or g.created_at, reverse=True)
        elif index == 4:  # Avaliação
            self.filtered_games.sort(key=lambda g: g.rating or 0, reverse=True)
        
        self._update_cards()
    
    def _scan_for_games(self):
        """Abre diálogo para escanear novos jogos"""
        from PySide6.QtWidgets import QFileDialog, QMessageBox
        import asyncio
        
        folder = QFileDialog.getExistingDirectory(
            self,
            "Selecione pasta para escanear",
            ""
        )
        
        if folder:
            # Executar scan assíncrono
            loop = asyncio.new_event_loop()
            asyncio.set_event_loop(loop)
            
            added = loop.run_until_complete(
                game_manager.scan_and_add_games([folder])
            )
            
            loop.close()
            
            QMessageBox.information(
                self,
                "Scan Completo",
                f"{added} novo(s) jogo(s) adicionado(s) à biblioteca!"
            )
            
            self._load_games()
    
    def _on_game_clicked(self, game_id: int):
        """Handler quando um jogo é clicado"""
        self.game_selected.emit(game_id)
        
        # Navegar para visualização de detalhes
        if self.detail_view:
            self.detail_view.load_game(game_id)
    
    def refresh(self):
        """Atualiza a visualização"""
        self._load_games()