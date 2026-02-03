"""
Visualização do perfil do usuário
Avatar, nome, estatísticas gerais - Interface Premium
"""

from PySide6.QtWidgets import (QWidget, QVBoxLayout, QHBoxLayout, QLabel,
                               QPushButton, QLineEdit, QFrame, QFileDialog,
                               QMessageBox, QGridLayout, QGraphicsDropShadowEffect)
from PySide6.QtCore import Qt, QSize
from PySide6.QtGui import QPixmap, QPainter, QPainterPath, QColor, QLinearGradient, QBrush, QPen
from pathlib import Path
import shutil

from core.config import config
from core.database import db, Game
from .themes.theme_manager import theme_manager


class StatCard(QFrame):
    """Card de estatística estilizado"""
    def __init__(self, title, value, icon="📊", parent=None):
        super().__init__(parent)
        self.setObjectName("gameCard")
        self.setMinimumWidth(180)
        
        layout = QVBoxLayout(self)
        layout.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        # Ícone
        icon_label = QLabel(icon)
        icon_label.setStyleSheet("font-size: 24pt; background: transparent;")
        icon_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(icon_label)
        
        # Valor
        self.value_label = QLabel(value)
        self.value_label.setStyleSheet("font-size: 22pt; font-weight: bold; color: #ffffff;")
        self.value_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(self.value_label)
        
        # Título
        title_label = QLabel(title)
        title_label.setStyleSheet("font-size: 10pt; color: #aaa; text-transform: uppercase; letter-spacing: 1px;")
        title_label.setAlignment(Qt.AlignmentFlag.AlignCenter)
        layout.addWidget(title_label)

    def set_value(self, value):
        self.value_label.setText(value)


class ProfileView(QWidget):
    """Visualização do perfil do usuário"""
    
    def __init__(self, parent=None):
        super().__init__(parent)
        self._setup_ui()
        self._load_profile()
    
    def _setup_ui(self):
        """Configura interface"""
        main_layout = QVBoxLayout(self)
        main_layout.setContentsMargins(0, 0, 0, 0)
        main_layout.setSpacing(0)
        
        # ==================== BANNER ====================
        self.banner = QFrame()
        self.banner.setFixedHeight(200)
        self.banner.setStyleSheet("""
            QFrame {
                background: qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 #000000, stop:1 #222222);
                border-bottom: 2px solid rgba(255, 255, 255, 0.1);
            }
        """)
        
        # Layout sobre o banner para posicionar o título
        banner_layout = QVBoxLayout(self.banner)
        banner_layout.setContentsMargins(40, 40, 40, 0)
        
        title = QLabel("PERFIL DE JOGADOR")
        title.setObjectName("titleLabel")
        title.setStyleSheet("font-size: 36pt; font-weight: 900; letter-spacing: 4px; color: rgba(255, 255, 255, 0.2);")
        banner_layout.addWidget(title)
        
        main_layout.addWidget(self.banner)
        
        # ==================== CONTEÚDO PRINCIPAL ====================
        content_widget = QWidget()
        content_layout = QVBoxLayout(content_widget)
        content_layout.setContentsMargins(40, 0, 40, 40)
        content_layout.setSpacing(30)
        
        # Container do Perfil (Avatar + Info) - Sobreposto ao banner (margem negativa)
        profile_header = QFrame()
        profile_header.setObjectName("gameCard")
        profile_header.setStyleSheet("""
            QFrame#gameCard {
                border-radius: 15px;
                border: 1px solid rgba(255, 255, 255, 0.1);
            }
        """)
        
        header_layout = QHBoxLayout(profile_header)
        header_layout.setContentsMargins(30, 30, 30, 30)
        header_layout.setSpacing(30)
        
        # --- Avatar Section ---
        avatar_container = QVBoxLayout()
        avatar_container.setAlignment(Qt.AlignmentFlag.AlignCenter)
        
        self.avatar_label = QLabel()
        self.avatar_label.setFixedSize(180, 180)
        self.avatar_label.setScaledContents(True)
        # Borda brilhante será aplicada via código ou stylesheet específico
        avatar_container.addWidget(self.avatar_label)
        
        change_avatar_btn = QPushButton("📷 Alterar Foto")
        change_avatar_btn.setCursor(Qt.CursorShape.PointingHandCursor)
        change_avatar_btn.clicked.connect(self._change_avatar)
        change_avatar_btn.setStyleSheet("font-size: 9pt; padding: 6px 12px;")
        avatar_container.addWidget(change_avatar_btn)
        
        header_layout.addLayout(avatar_container)
        
        # --- Info Section ---
        info_layout = QVBoxLayout()
        info_layout.setAlignment(Qt.AlignmentFlag.AlignVCenter)
        
        label_nome = QLabel("NOME DE USUÁRIO")
        label_nome.setStyleSheet("color: #888; font-size: 9pt; font-weight: bold; letter-spacing: 1px;")
        info_layout.addWidget(label_nome)
        
        name_edit_layout = QHBoxLayout()
        self.name_input = QLineEdit()
        self.name_input.setPlaceholderText("Digite seu nome")
        self.name_input.setStyleSheet("""
            QLineEdit {
                font-size: 24pt;
                font-weight: bold;
                background: transparent;
                border: none;
                border-bottom: 2px solid #444;
                padding: 5px;
            }
            QLineEdit:focus {
                border-bottom: 2px solid #00f0ff;
            }
        """)
        name_edit_layout.addWidget(self.name_input)
        
        save_name_btn = QPushButton("Salvar")
        save_name_btn.clicked.connect(self._save_name)
        save_name_btn.setFixedWidth(80)
        name_edit_layout.addWidget(save_name_btn)
        
        info_layout.addLayout(name_edit_layout)
        
        # Badges / Status (Decorativo)
        badges_layout = QHBoxLayout()
        badges_layout.setSpacing(10)
        
        for badge_text in ["VIP MEMBER", "BETA TESTER", "PRO GAMER"]:
            badge = QLabel(badge_text)
            badge.setStyleSheet("""
                background-color: rgba(255, 255, 255, 0.1);
                border-radius: 4px;
                padding: 4px 8px;
                font-size: 8pt;
                color: #aaa;
            """)
            badges_layout.addWidget(badge)
        badges_layout.addStretch()
        info_layout.addLayout(badges_layout)
        
        header_layout.addLayout(info_layout)
        header_layout.addStretch()
        
        # Adicionar header ao layout principal com margem negativa para subir no banner
        content_layout.addWidget(profile_header)
        # Ajuste manual de posição seria complexo sem margens negativas CSS, 
        # então vamos apenas posicionar logo abaixo do banner visualmente integrado
        
        # ==================== ESTATÍSTICAS ====================
        stats_title = QLabel("ESTATÍSTICAS GERAIS")
        stats_title.setStyleSheet("font-size: 14pt; font-weight: bold; color: #fff; margin-top: 20px; letter-spacing: 2px;")
        content_layout.addWidget(stats_title)
        
        stats_grid = QHBoxLayout()
        stats_grid.setSpacing(20)
        
        self.card_total_games = StatCard("Total de Jogos", "0", "🎮")
        self.card_time_played = StatCard("Horas Jogadas", "0h", "⏳")
        self.card_most_played = StatCard("Favorito", "-", "🏆")
        
        stats_grid.addWidget(self.card_total_games)
        stats_grid.addWidget(self.card_time_played)
        stats_grid.addWidget(self.card_most_played)
        
        content_layout.addLayout(stats_grid)
        
        # Botão Atualizar
        refresh_container = QHBoxLayout()
        refresh_btn = QPushButton("🔄 Sincronizar Dados")
        refresh_btn.clicked.connect(self._load_statistics)
        refresh_btn.setFixedWidth(200)
        refresh_container.addWidget(refresh_btn)
        refresh_container.addStretch()
        
        content_layout.addLayout(refresh_container)
        content_layout.addStretch()
        
        main_layout.addWidget(content_widget)
        
        # Ajustar background do widget principal
        self.setAttribute(Qt.WidgetAttribute.WA_StyledBackground, True)

    def update_theme(self):
        """Atualiza cores e estilos com base no tema atual"""
        theme = theme_manager.get_current_theme()
        colors = theme.COLORS
        
        # Banner Gradient
        if 'accent_cyan' in colors: # Kuronami ou similar
            gradient = f"qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {colors['bg_primary']}, stop:1 {colors['bg_secondary']})"
            border_color = colors.get('accent_cyan', '#fff')
        else: # Vaporwave ou default
            gradient = f"qlineargradient(x1:0, y1:0, x2:1, y2:1, stop:0 {colors['bg_primary']}, stop:1 {colors['bg_secondary']})"
            border_color = colors.get('accent_pink', '#fff')
            
        self.banner.setStyleSheet(f"""
            QFrame {{
                background: {gradient};
                border-bottom: 2px solid {border_color};
            }}
        """)
        
        # Profile Header
        header_border = colors.get('border', 'rgba(255, 255, 255, 0.1)')
        header_bg = colors.get('card_bg', 'rgba(0, 0, 0, 0.5)')
        
        # Encontrar o profile_header (é o primeiro filho do layout de conteudo)
        profile_header = self.findChild(QFrame, "gameCard")
        if profile_header:
            profile_header.setStyleSheet(f"""
                QFrame#gameCard {{
                    background-color: {header_bg};
                    border-radius: 15px;
                    border: 1px solid {header_border};
                }}
            """)

        # Stat Cards
        cards = [self.card_total_games, self.card_time_played, self.card_most_played]
        for card in cards:
            card.setStyleSheet(f"""
                QFrame#gameCard {{
                    background-color: {colors.get('card_bg', 'rgba(0,0,0,0.5)')};
                    border: 1px solid {colors.get('border', '#555')};
                    border-radius: 8px;
                }}
            """)
            # Atualizar cor do valor
            card.value_label.setStyleSheet(f"font-size: 22pt; font-weight: bold; color: {colors['text_primary']};")

    def _load_profile(self):
        """Carrega dados do perfil"""
        # Nome
        name = config.get('user_profile.name', 'Jogador Nexus')
        self.name_input.setText(name)
        
        # Avatar
        self._update_avatar_display()
        
        # Estatísticas
        self._load_statistics()
        
        # Aplicar tema
        self.update_theme()
    
    def _update_avatar_display(self):
        """Atualiza exibição do avatar"""
        avatar_path = config.get('user_profile.avatar_path', '')
        size = 180
        
        if avatar_path and Path(avatar_path).exists():
            pixmap = QPixmap(avatar_path)
        else:
            # Avatar padrão (gradiente ou cor sólida)
            pixmap = QPixmap(size, size)
            pixmap.fill(QColor("#333333"))
            
            painter = QPainter(pixmap)
            painter.setPen(Qt.PenStyle.NoPen)
            painter.setBrush(QColor("#444444"))
            painter.drawEllipse(20, 20, size-40, size-40)
            painter.end()
            
        # Criar máscara circular
        rounded = self._create_circular_pixmap(pixmap, size)
        self.avatar_label.setPixmap(rounded)

    def _create_circular_pixmap(self, pixmap: QPixmap, size: int) -> QPixmap:
        """Cria pixmap circular com borda de alta qualidade"""
        # Redimensionar mantendo aspecto
        if pixmap.width() > pixmap.height():
            scaled = pixmap.scaledToHeight(size, Qt.TransformationMode.SmoothTransformation)
        else:
            scaled = pixmap.scaledToWidth(size, Qt.TransformationMode.SmoothTransformation)
        
        # Cortar quadrado central
        crop_x = (scaled.width() - size) // 2
        crop_y = (scaled.height() - size) // 2
        cropped = scaled.copy(crop_x, crop_y, size, size)
        
        # Criar resultado
        result = QPixmap(size, size)
        result.fill(Qt.GlobalColor.transparent)
        
        painter = QPainter(result)
        painter.setRenderHint(QPainter.RenderHint.Antialiasing)
        
        # Criar path circular
        path = QPainterPath()
        path.addEllipse(2, 2, size-4, size-4) # Pequena margem para borda
        
        painter.setClipPath(path)
        painter.drawPixmap(0, 0, cropped)
        
        # Desenhar borda
        painter.setClipping(False)
        
        # Borda colorida
        border_color = QColor("#00f0ff") # Ciano padrão
        
        # Tentar pegar cor do tema se possível, mas aqui estamos em método helper
        # Poderíamos passar a cor como argumento, mas por enquanto hardcoded ciano que combina com ambos
        
        pen = QPen(border_color, 4)
        painter.setPen(pen)
        painter.setBrush(Qt.BrushStyle.NoBrush)
        painter.drawEllipse(2, 2, size-4, size-4)
        
        painter.end()
        
        return result
    
    def _change_avatar(self):
        """Altera foto do perfil"""
        file_path, _ = QFileDialog.getOpenFileName(
            self,
            "Selecione uma Imagem",
            "",
            "Imagens (*.png *.jpg *.jpeg *.bmp)"
        )
        
        if file_path:
            # Criar diretório se não existir
            profiles_dir = config.paths.PROFILES_DIR
            profiles_dir.mkdir(parents=True, exist_ok=True)
            
            # Copiar para pasta de perfis
            ext = Path(file_path).suffix
            dest_path = profiles_dir / f"avatar{ext}"
            
            try:
                shutil.copy2(file_path, dest_path)
                config.set('user_profile.avatar_path', str(dest_path))
                self._update_avatar_display()
                QMessageBox.information(self, "Sucesso", "Foto de perfil atualizada!")
            except Exception as e:
                QMessageBox.critical(self, "Erro", f"Erro ao salvar imagem: {e}")

    def _save_name(self):
        """Salva nome do usuário"""
        name = self.name_input.text().strip()
        if name:
            config.set('user_profile.name', name)
            QMessageBox.information(self, "Sucesso", "Nome salvo com sucesso!")
            
    def _load_statistics(self):
        """Carrega e calcula estatísticas"""
        session = db.get_session()
        try:
            # Total de jogos
            total_games = session.query(Game).count()
            self.card_total_games.set_value(str(total_games))
            
            # Tempo total
            games = session.query(Game).all()
            total_minutes = sum(g.total_playtime_minutes for g in games)
            hours = total_minutes // 60
            mins = total_minutes % 60
            self.card_time_played.set_value(f"{hours}h {mins}m")
            
            # Jogo mais jogado
            most_played = session.query(Game).order_by(Game.total_playtime_minutes.desc()).first()
            if most_played and most_played.total_playtime_minutes > 0:
                self.card_most_played.set_value(most_played.name[:15] + "..." if len(most_played.name) > 15 else most_played.name)
            else:
                self.card_most_played.set_value("-")
                
        except Exception as e:
            print(f"Erro ao carregar estatísticas: {e}")
        finally:
            session.close()
