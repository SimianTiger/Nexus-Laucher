"""
Tema Vaporwave - Estética retrô-futurista dos anos 80/90
Cores vibrantes, néon, e visual nostálgico
"""

from PySide6.QtGui import QPalette, QColor
from PySide6.QtCore import Qt


class VaporwaveTheme:
    """Tema visual Vaporwave"""
    
    # Paleta de cores Vaporwave
    COLORS = {
        'bg_primary': '#1a0033',      # Roxo escuro profundo
        'bg_secondary': '#2d1b4e',    # Roxo médio
        'bg_tertiary': '#4a2c6b',     # Roxo claro
        
        'accent_pink': '#ff6ec7',     # Rosa néon
        'accent_cyan': '#00f0ff',     # Ciano néon
        'accent_purple': '#bd93f9',   # Roxo pastel
        
        'text_primary': '#ffffff',
        'text_secondary': '#d4a5f5',
        'text_muted': '#8b7ba8',
        
        'button_bg': '#ff6ec7',
        'button_hover': '#ff8fd4',
        'button_pressed': '#ff5bb8',
        
        'card_bg': 'rgba(74, 44, 107, 0.6)',
        'card_hover': 'rgba(74, 44, 107, 0.9)',
        
        'border': '#bd93f9',
    }
    
    def get_palette(self) -> QPalette:
        """Retorna paleta Qt para o tema"""
        palette = QPalette()
        
        # Background
        palette.setColor(QPalette.ColorRole.Window, QColor(self.COLORS['bg_primary']))
        palette.setColor(QPalette.ColorRole.Base, QColor(self.COLORS['bg_secondary']))
        palette.setColor(QPalette.ColorRole.AlternateBase, QColor(self.COLORS['bg_tertiary']))
        
        # Text
        palette.setColor(QPalette.ColorRole.Text, QColor(self.COLORS['text_primary']))
        palette.setColor(QPalette.ColorRole.WindowText, QColor(self.COLORS['text_primary']))
        palette.setColor(QPalette.ColorRole.BrightText, QColor(self.COLORS['accent_pink']))
        
        # Buttons
        palette.setColor(QPalette.ColorRole.Button, QColor(self.COLORS['button_bg']))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor('#000000'))
        
        # Highlights
        palette.setColor(QPalette.ColorRole.Highlight, QColor(self.COLORS['accent_cyan']))
        palette.setColor(QPalette.ColorRole.HighlightedText, QColor('#000000'))
        
        return palette
    
    def get_stylesheet(self) -> str:
        """Retorna stylesheet CSS completo do tema"""
        return f"""
        /* ==================== GLOBAL ==================== */
        QWidget {{
            background-color: {self.COLORS['bg_primary']};
            color: {self.COLORS['text_primary']};
            font-family: 'Segoe UI', 'Courier New', sans-serif;
            font-size: 10pt;
        }}
        
        /* ==================== MAIN WINDOW ==================== */
        QMainWindow {{
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 {self.COLORS['bg_primary']},
                stop:1 {self.COLORS['bg_secondary']}
            );
        }}
        
        /* ==================== BUTTONS ==================== */
        QPushButton {{
            background-color: {self.COLORS['bg_secondary']};
            color: {self.COLORS['accent_pink']};
            border: 2px solid {self.COLORS['accent_pink']};
            border-radius: 8px;
            padding: 12px 24px;
            font-weight: bold;
            font-size: 11pt;
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        QPushButton:hover {{
            background-color: {self.COLORS['bg_tertiary']};
            border-color: {self.COLORS['accent_cyan']};
            color: {self.COLORS['accent_cyan']};
        }}
        
        QPushButton:pressed {{
            background-color: {self.COLORS['accent_pink']};
            color: #ffffff;
            border-color: {self.COLORS['accent_pink']};
            padding-top: 14px;
            padding-bottom: 10px;
        }}
        
        QPushButton:disabled {{
            background-color: {self.COLORS['bg_tertiary']};
            color: {self.COLORS['text_muted']};
            border-color: {self.COLORS['text_muted']};
        }}
        
        /* Play Button - Special styling */
        QPushButton#playButton {{
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:0,
                stop:0 {self.COLORS['accent_pink']},
                stop:1 {self.COLORS['accent_cyan']}
            );
            color: #000000;
            font-size: 14pt;
            padding: 16px 48px;
            border: 3px solid {self.COLORS['accent_cyan']};
        }}
        
        QPushButton#playButton:hover {{
            border: 3px solid #ffffff;
        }}
        
        /* ==================== CARDS (Game Items) ==================== */
        QFrame#gameCard {{
            background-color: {self.COLORS['card_bg']};
            border: 2px solid {self.COLORS['border']};
            border-radius: 12px;
        }}
        
        QFrame#gameCard:hover {{
            background-color: {self.COLORS['card_hover']};
            border-color: {self.COLORS['accent_cyan']};
        }}
        
        /* ==================== LABELS ==================== */
        QLabel {{
            color: {self.COLORS['text_primary']};
            background: transparent;
        }}
        
        QLabel#titleLabel {{
            font-size: 28pt;
            font-weight: bold;
            color: {self.COLORS['accent_pink']};
            font-family: 'Impact', 'Segoe UI', sans-serif;
            letter-spacing: 2px;
        }}
        
        QLabel#gameTitle {{
            font-size: 16pt;
            font-weight: bold;
            color: {self.COLORS['accent_cyan']};
        }}
        
        QLabel#gameDescription {{
            color: {self.COLORS['text_secondary']};
            font-size: 10pt;
            line-height: 1.4;
        }}
        
        /* ==================== SCROLL AREAS ==================== */
        QScrollArea {{
            border: none;
            background: transparent;
        }}
        
        QScrollBar:vertical {{
            background: {self.COLORS['bg_secondary']};
            width: 14px;
            border-radius: 7px;
            margin: 0px;
        }}
        
        QScrollBar::handle:vertical {{
            background: {self.COLORS['accent_purple']};
            border-radius: 7px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: {self.COLORS['accent_pink']};
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        
        /* ==================== LINE EDIT (Input Fields) ==================== */
        QLineEdit {{
            background-color: {self.COLORS['bg_secondary']};
            border: 2px solid {self.COLORS['border']};
            border-radius: 6px;
            padding: 8px 12px;
            color: {self.COLORS['text_primary']};
            selection-background-color: {self.COLORS['accent_pink']};
        }}
        
        QLineEdit:focus {{
            border-color: {self.COLORS['accent_cyan']};
        }}
        
        /* ==================== COMBO BOX ==================== */
        QComboBox {{
            background-color: {self.COLORS['bg_secondary']};
            border: 2px solid {self.COLORS['border']};
            border-radius: 6px;
            padding: 8px 12px;
            color: {self.COLORS['text_primary']};
        }}
        
        QComboBox:hover {{
            border-color: {self.COLORS['accent_cyan']};
        }}
        
        QComboBox::drop-down {{
            border: none;
            width: 30px;
        }}
        
        QComboBox QAbstractItemView {{
            background-color: {self.COLORS['bg_secondary']};
            border: 1px solid {self.COLORS['border']};
            selection-background-color: {self.COLORS['accent_pink']};
            color: {self.COLORS['text_primary']};
        }}
        
        /* ==================== PROGRESS BAR ==================== */
        QProgressBar {{
            background-color: {self.COLORS['bg_secondary']};
            border: 1px solid {self.COLORS['border']};
            border-radius: 4px;
            text-align: center;
        }}
        
        QProgressBar::chunk {{
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:0,
                stop:0 {self.COLORS['accent_pink']},
                stop:1 {self.COLORS['accent_cyan']}
            );
            border-radius: 3px;
        }}
        """
