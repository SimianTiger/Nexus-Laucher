"""
Módulo core - Lógica central da aplicação
"""

from .config import config, Config
from .database import db, DatabaseManager, Game, GameSession
from .game_detector import detector, GameDetector
from .game_manager import game_manager, GameManager

__all__ = [
    'config',
    'Config',
    'db',
    'DatabaseManager',
    'Game',
    'GameSession',
    'detector',
    'GameDetector',
    'game_manager',
    'GameManager'
]