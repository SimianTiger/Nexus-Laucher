"""
Tema Kuronami - Inspirado na skin Vandal Kuronami do Valorant
Visual futurista, tecnológico, com toques de azul elétrico e preto
"""

from PySide6.QtGui import QPalette, QColor
from PySide6.QtCore import Qt


class KuronamiTheme:
    """Tema visual Kuronami - Futurista tecnológico"""
    
    # Paleta de cores Kuronami
    COLORS = {
        'bg_primary': '#0a0e1a',      # Preto azulado profundo
        'bg_secondary': '#141b2d',    # Azul escuro
        'bg_tertiary': '#1e2940',     # Azul médio
        
        'accent_cyan': '#00fff0',     # Ciano elétrico
        'accent_blue': '#0066ff',     # Azul vibrante
        'accent_white': '#e6f7ff',    # Branco azulado
        'accent_danger': '#ff3333',   # Vermelho alerta
        
        'text_primary': '#ffffff',
        'text_secondary': '#b0d4ff',
        'text_muted': '#6b7d99',
        
        'button_bg': 'rgba(0, 102, 255, 0.2)',
        'button_hover': 'rgba(0, 255, 240, 0.15)',
        'button_pressed': 'rgba(0, 102, 255, 0.4)',
        
        'card_bg': 'rgba(20, 27, 45, 0.8)',
        'card_hover': 'rgba(30, 41, 64, 0.95)',
        
        'border': '#00fff0',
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
        palette.setColor(QPalette.ColorRole.BrightText, QColor(self.COLORS['accent_cyan']))
        
        # Buttons
        palette.setColor(QPalette.ColorRole.Button, QColor(self.COLORS['bg_tertiary']))
        palette.setColor(QPalette.ColorRole.ButtonText, QColor('#ffffff'))
        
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
            font-family: 'Segoe UI', 'Roboto', Arial, sans-serif;
            font-size: 10pt;
        }}
        
        /* ==================== MAIN WINDOW ==================== */
        QMainWindow {{
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:1,
                stop:0 {self.COLORS['bg_primary']},
                stop:0.6 #0d1220,
                stop:1 {self.COLORS['bg_secondary']}
            );
        }}
        
        /* ==================== BUTTONS ==================== */
        QPushButton {{
            background-color: {self.COLORS['button_bg']};
            color: {self.COLORS['text_primary']};
            border: 1px solid {self.COLORS['accent_blue']};
            border-radius: 4px;
            padding: 12px 24px;
            font-weight: 600;
            font-size: 10pt;
            text-transform: uppercase;
            letter-spacing: 1.5px;
        }}
        
        QPushButton:hover {{
            background-color: {self.COLORS['button_hover']};
            border: 1px solid {self.COLORS['accent_cyan']};
            color: {self.COLORS['accent_cyan']};
        }}
        
        QPushButton:pressed {{
            background-color: {self.COLORS['button_pressed']};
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
                stop:0 {self.COLORS['accent_blue']},
                stop:1 rgba(0, 255, 240, 0.5)
            );
            font-size: 14pt;
            padding: 16px 48px;
            border: 2px solid {self.COLORS['accent_cyan']};
            font-weight: bold;
            color: #ffffff;
        }}
        
        QPushButton#playButton:hover {{
            background: qlineargradient(
                x1:0, y1:0, x2:1, y2:0,
                stop:0 {self.COLORS['accent_cyan']},
                stop:1 {self.COLORS['accent_blue']}
            );
            color: #000000;
            border: 2px solid #ffffff;
        }}
        
        /* ==================== CARDS (Game Items) ==================== */
        QFrame#gameCard {{
            background-color: {self.COLORS['card_bg']};
            border: 1px solid rgba(0, 255, 240, 0.1);
            border-radius: 0px; /* Sharp edges for Kuronami */
            border-left: 2px solid {self.COLORS['accent_blue']};
        }}
        
        QFrame#gameCard:hover {{
            background-color: {self.COLORS['card_hover']};
            border: 1px solid {self.COLORS['accent_cyan']};
            border-left: 4px solid {self.COLORS['accent_cyan']};
        }}
        
        /* ==================== LABELS ==================== */
        QLabel {{
            color: {self.COLORS['text_primary']};
            background: transparent;
        }}
        
        QLabel#titleLabel {{
            font-size: 32pt;
            font-weight: 300;
            color: {self.COLORS['accent_cyan']};
            font-family: 'Segoe UI Light', 'Segoe UI', sans-serif;
            text-transform: uppercase;
            letter-spacing: 4px;
            border-bottom: 1px solid {self.COLORS['accent_blue']};
            padding-bottom: 10px;
        }}
        
        QLabel#gameTitle {{
            font-size: 14pt;
            font-weight: 600;
            color: {self.COLORS['accent_white']};
            text-transform: uppercase;
            letter-spacing: 1px;
        }}
        
        QLabel#gameDescription {{
            color: {self.COLORS['text_secondary']};
            font-size: 9pt;
            line-height: 1.5;
        }}
        
        /* ==================== SCROLL AREAS ==================== */
        QScrollArea {{
            border: none;
            background: transparent;
        }}
        
        QScrollBar:vertical {{
            background: {self.COLORS['bg_primary']};
            width: 8px;
            border-radius: 0px;
            margin: 0px;
        }}
        
        QScrollBar::handle:vertical {{
            background: {self.COLORS['accent_blue']};
            border-radius: 0px;
            min-height: 30px;
        }}
        
        QScrollBar::handle:vertical:hover {{
            background: {self.COLORS['accent_cyan']};
        }}
        
        QScrollBar::add-line:vertical, QScrollBar::sub-line:vertical {{
            height: 0px;
        }}
        
        /* ==================== LINE EDIT (Input Fields) ==================== */
        QLineEdit {{
            background-color: {self.COLORS['bg_secondary']};
            border: 1px solid {self.COLORS['bg_tertiary']};
            border-radius: 2px;
            padding: 8px 12px;
            color: {self.COLORS['accent_cyan']};
            font-family: 'Consolas', 'Courier New', monospace;
        }}
        
        QLineEdit:focus {{
            border: 1px solid {self.COLORS['accent_cyan']};
            background-color: rgba(0, 255, 240, 0.05);
        }}
        
        /* ==================== COMBO BOX ==================== */
        QComboBox {{
            background-color: {self.COLORS['bg_secondary']};
            border: 1px solid {self.COLORS['bg_tertiary']};
            border-radius: 2px;
            padding: 8px 12px;
            color: {self.COLORS['text_primary']};
        }}
        
        QComboBox:hover {{
            border-color: {self.COLORS['accent_cyan']};
        }}
        
        QComboBox::drop-down {{
            border: none;
            width: 25px;
            background: {self.COLORS['bg_tertiary']};
        }}
        
        QComboBox QAbstractItemView {{
            background-color: {self.COLORS['bg_secondary']};
            border: 1px solid {self.COLORS['accent_blue']};
            selection-background-color: {self.COLORS['accent_blue']};
            color: {self.COLORS['text_primary']};
        }}
        
        /* ==================== PROGRESS BAR ==================== */
        QProgressBar {{
            background-color: {self.COLORS['bg_secondary']};
            border: none;
            border-radius: 0px;
            text-align: center;
            color: {self.COLORS['text_primary']};
        }}
        
        QProgressBar::chunk {{
            background-color: {self.COLORS['accent_cyan']};
        }}
        """
