"""
Módulo de API - Integração com serviços externos
"""

from .igdb_client import igdb, IGDBClient
from .image_downloader import image_dl, ImageDownloader

__all__ = [
    'igdb',
    'IGDBClient',
    'image_dl',
    'ImageDownloader'
]