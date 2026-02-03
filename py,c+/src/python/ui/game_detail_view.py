"""
Visualização detalhada de um jogo individual
Mostra informações completas, screenshots, estatísticas e botão de jogar
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton, QScrollArea, QFrame, QGridLayout,
                               QProgressBar, QMessageBox)
from PySide6.QtCore import Qt, QTimer, Signal
from PySide6.QtGui import QPixmap
import json
from datetime import datetime

from core.game_manager import game_manager
from core.database import db


class GameDetailView(QWidget):
    """Visualização detalhada de um jogo"""
    
    back_clicked = Signal()  # Sinal para voltar à biblioteca
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self.current_game = None
        self.is_game_running = False
        self.metrics_timer = None
        
        self._setup_ui()
    
    def _setup_ui(self):
        """Configura interface"""
        layout = QVBoxLayout(self)
        layout.setContentsMargins(40, 40, 40, 40)
        layout.setSpacing(25)
        
        # Botão voltar
        back_btn = QPushButton("← Voltar para Biblioteca")
        back_btn.setMaximumWidth(200)
        back_btn.clicked.connect(self.back_clicked.emit)
        layout.addWidget(back_btn)
        
        # Área de scroll
        scroll = QScrollArea()
        scroll.setWidgetResizable(True)
        scroll.setHorizontalScrollBarPolicy(Qt.ScrollBarPolicy.ScrollBarAlwaysOff)
        
        content = QWidget()
        self.content_layout = QVBoxLayout(content)
        self.content_layout.setSpacing(25)
        
        # Header com capa e informações básicas
        header_layout = QHBoxLayout()
        
        # Capa grande
        self.cover_label = QLabel()
        self.cover_label.setFixedSize(300, 400)
        self.cover_label.setScaledContents(True)
        self.cover_label.setStyleSheet("border-radius: 12px; background-color: #222;")
        header_layout.addWidget(self.cover_label)
        
        # Informações
        info_layout = QVBoxLayout()
        info_layout.setSpacing(15)
        
        self.title_label = QLabel()
        self.title_label.setObjectName("titleLabel")
        self.title_label.setWordWrap(True)
        info_layout.addWidget(self.title_label)
        
        self.genre_label = QLabel()
        self.genre_label.setStyleSheet("font-size: 11pt; color: #888;")
        info_layout.addWidget(self.genre_label)
        
        self.developer_label = QLabel()
        self.developer_label.setStyleSheet("font-size: 10pt; color: #999;")
        info_layout.addWidget(self.developer_label)
        
        self.rating_label = QLabel()
        self.rating_label.setStyleSheet("font-size: 12pt; font-weight: bold;")
        info_layout.addWidget(self.rating_label)
        
        info_layout.addSpacing(20)
        
        # Estatísticas
        stats_frame = QFrame()
        stats_frame.setObjectName("gameCard")
        stats_layout = QVBoxLayout(stats_frame)
        
        stats_title = QLabel("📊 Estatísticas")
        stats_title.setStyleSheet("font-size: 12pt; font-weight: bold;")
        stats_layout.addWidget(stats_title)
        
        self.playtime_label = QLabel()
        stats_layout.addWidget(self.playtime_label)
        
        self.last_played_label = QLabel()
        stats_layout.addWidget(self.last_played_label)
        
        self.times_played_label = QLabel()
        stats_layout.addWidget(self.times_played_label)
        
        info_layout.addWidget(stats_frame)
        info_layout.addStretch()
        
        # Botão JOGAR
        self.play_button = QPushButton("▶ JOGAR")
        self.play_button.setObjectName("playButton")
        self.play_button.setMinimumHeight(60)
        self.play_button.clicked.connect(self._launch_game)
        info_layout.addWidget(self.play_button)
        
        # Status do jogo
        self.status_label = QLabel()
        self.status_label.setStyleSheet("font-size: 11pt; font-weight: bold; color: #0f0;")
        self.status_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        self.status_label.hide()
        info_layout.addWidget(self.status_label)
        
        # Métricas em tempo real
        self.metrics_frame = QFrame()
        self.metrics_frame.setObjectName("gameCard")
        metrics_layout = QVBoxLayout(self.metrics_frame)
        
        self.cpu_label = QLabel("CPU: --")
        metrics_layout.addWidget(self.cpu_label)
        
        self.ram_label = QLabel("RAM: --")
        metrics_layout.addWidget(self.ram_label)
        
        self.metrics_frame.hide()
        info_layout.addWidget(self.metrics_frame)
        
        header_layout.addLayout(info_layout)
        self.content_layout.addLayout(header_layout)
        
        # Descrição
        desc_label = QLabel("Sobre o Jogo")
        desc_label.setStyleSheet("font-size: 14pt; font-weight: bold; margin-top: 20px;")
        self.content_layout.addWidget(desc_label)
        
        self.description_label = QLabel()
        self.description_label.setObjectName("gameDescription")
        self.description_label.setWordWrap(True)
        self.description_label.setTextInteractionFlags(Qt.TextInteractionFlag.TextSelectableByMouse)
        self.content_layout.addWidget(self.description_label)
        
        # Screenshots
        screenshots_label = QLabel("Screenshots")
        screenshots_label.setStyleSheet("font-size: 14pt; font-weight: bold; margin-top: 20px;")
        self.content_layout.addWidget(screenshots_label)
        
        self.screenshots_layout = QHBoxLayout()
        self.screenshots_layout.setSpacing(15)
        self.content_layout.addLayout(self.screenshots_layout)
        
        self.content_layout.addStretch()
        
        scroll.setWidget(content)
        layout.addWidget(scroll)
    
    def load_game(self, game_id: int):
        """Carrega informações de um jogo"""
        self.current_game = db.get_game_by_id(game_id)
        
        if not self.current_game:
            return
        
        # Título
        self.title_label.setText(self.current_game.name)
        
        # Gênero
        if self.current_game.genre:
            self.genre_label.setText(f"🎮 {self.current_game.genre}")
        else:
            self.genre_label.setText("Gênero desconhecido")
        
        # Desenvolvedor
        if self.current_game.developer:
            self.developer_label.setText(f"🏢 {self.current_game.developer}")
        else:
            self.developer_label.setText("")
        
        # Avaliação
        if self.current_game.rating:
            self.rating_label.setText(f"⭐ {self.current_game.rating:.1f}/100")
        else:
            self.rating_label.setText("")
        
        # Capa
        if self.current_game.cover_path:
            pixmap = QPixmap(self.current_game.cover_path)
            self.cover_label.setPixmap(pixmap)
        else:
            self.cover_label.clear()
            self.cover_label.setText("Sem Capa")
            self.cover_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Estatísticas
        hours = (self.current_game.total_playtime_minutes or 0) // 60
        minutes = (self.current_game.total_playtime_minutes or 0) % 60
        self.playtime_label.setText(f"⏱️ Tempo Total: {hours}h {minutes}min")
        
        if self.current_game.last_played:
            last_played = self.current_game.last_played.strftime("%d/%m/%Y %H:%M")
            self.last_played_label.setText(f"🕐 Última Sessão: {last_played}")
        else:
            self.last_played_label.setText("🕐 Nunca jogado")
        
        self.times_played_label.setText(f"🎯 Sessões: {self.current_game.times_played or 0}")
        
        # Descrição
        if self.current_game.description:
            self.description_label.setText(self.current_game.description)
        else:
            self.description_label.setText("Nenhuma descrição disponível.")
        
        # Screenshots
        self._load_screenshots()
    
    def _load_screenshots(self):
        """Carrega screenshots do jogo"""
        # Limpar screenshots anteriores
        while self.screenshots_layout.count():
            item = self.screenshots_layout.takeAt(0)
            if item.widget():
                item.widget().deleteLater()
        
        if self.current_game.screenshots_paths:
            try:
                paths = json.loads(self.current_game.screenshots_paths)
                
                for path in paths[:4]:  # Máximo 4 screenshots
                    screenshot_label = QLabel()
                    screenshot_label.setFixedSize(280, 158)
                    screenshot_label.setScaledContents(True)
                    screenshot_label.setStyleSheet("border-radius: 8px;")
                    
                    pixmap = QPixmap(path)
                    screenshot_label.setPixmap(pixmap)
                    
                    self.screenshots_layout.addWidget(screenshot_label)
                
            except json.JSONDecodeError:
                pass
        
        self.screenshots_layout.addStretch()
    
    def _launch_game(self):
        """Lança o jogo"""
        if not self.current_game:
            return
        
        if self.is_game_running:
            QMessageBox.warning(
                self,
                "Jogo em Execução",
                "O jogo já está rodando!"
            )
            return
        
        success = game_manager.launch_game(self.current_game.id)
        
        if success:
            self.is_game_running = True
            self.status_label.setText("🎮 Jogo em execução...")
            self.status_label.show()
            self.play_button.setEnabled(False)
            self.metrics_frame.show()
            
            # Iniciar timer para atualizar métricas
            self.metrics_timer = QTimer()
            self.metrics_timer.timeout.connect(self._update_metrics)
            self.metrics_timer.start(2000)  # Atualizar a cada 2 segundos
        else:
            QMessageBox.critical(
                self,
                "Erro",
                "Não foi possível iniciar o jogo. Verifique se o executável está acessível."
            )
    
    def _update_metrics(self):
        """Atualiza métricas em tempo real"""
        if not game_manager.current_launcher:
            self._game_stopped()
            return
        
        if not game_manager.current_launcher.is_game_running():
            self._game_stopped()
            return
        
        metrics = game_manager.current_launcher.get_game_metrics()
        
        self.cpu_label.setText(f"CPU: {metrics.cpu_usage:.1f}%")
        self.ram_label.setText(f"RAM: {metrics.ram_usage_mb:.0f} MB")
    
    def _game_stopped(self):
        """Callback quando jogo é fechado"""
        self.is_game_running = False
        self.status_label.setText("✓ Jogo encerrado")
        self.play_button.setEnabled(True)
        self.metrics_frame.hide()
        
        if self.metrics_timer:
            self.metrics_timer.stop()
            self.metrics_timer = None
        
        # Recarregar estatísticas
        if self.current_game:
            self.load_game(self.current_game.id)