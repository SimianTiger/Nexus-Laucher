"""
Módulo para download e processamento de imagens (capas e screenshots)
"""

import requests
from pathlib import Path
from typing import Optional, List
from PIL import Image
import io

from core.config import config


class ImageDownloader:
    """Gerencia download e cache de imagens"""
    
    def __init__(self):
        self.covers_dir = config.paths.COVERS_DIR
        self.screenshots_dir = config.paths.SCREENSHOTS_DIR
    
    def download_image(self, url: str, save_path: Path) -> bool:
        """
        Baixa imagem de uma URL e salva localmente
        
        Args:
            url: URL da imagem
            save_path: Caminho onde salvar
            
        Returns:
            True se sucesso, False caso contrário
        """
        try:
            response = requests.get(url, timeout=10)
            
            if response.status_code == 200:
                # Salvar imagem
                with open(save_path, 'wb') as f:
                    f.write(response.content)
                
                # Validar que é uma imagem válida
                try:
                    Image.open(save_path).verify()
                    return True
                except:
                    save_path.unlink()  # Remover arquivo corrompido
                    return False
            else:
                print(f"Erro ao baixar imagem: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"Erro no download: {e}")
            return False
    
    def download_cover(self, url: str, game_id: int) -> Optional[str]:
        """
        Baixa capa do jogo
        
        Returns:
            Caminho da capa salva ou None
        """
        if not url:
            return None
        
        filename = f"cover_{game_id}.jpg"
        save_path = self.covers_dir / filename
        
        if self.download_image(url, save_path):
            return str(save_path)
        
        return None
    
    def download_screenshots(self, urls: List[str], game_id: int) -> List[str]:
        """
        Baixa screenshots do jogo
        
        Returns:
            Lista de caminhos das screenshots salvas
        """
        saved_paths = []
        
        for idx, url in enumerate(urls):
            if not url:
                continue
            
            filename = f"screenshot_{game_id}_{idx}.jpg"
            save_path = self.screenshots_dir / filename
            
            if self.download_image(url, save_path):
                saved_paths.append(str(save_path))
        
        return saved_paths
    
    def resize_cover(self, cover_path: str, width: int, height: int) -> Optional[str]:
        """Redimensiona capa para tamanho específico"""
        try:
            img = Image.open(cover_path)
            img_resized = img.resize((width, height), Image.Resampling.LANCZOS)
            
            # Salvar versão redimensionada
            resized_path = Path(cover_path).with_suffix('.resized.jpg')
            img_resized.save(resized_path, 'JPEG', quality=90)
            
            return str(resized_path)
        except Exception as e:
            print(f"Erro ao redimensionar: {e}")
            return None


# Instância global
image_dl = ImageDownloader()