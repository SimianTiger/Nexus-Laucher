"""
Utilitários para processamento de imagens
Redimensionamento, corte, efeitos e otimização
"""

from PIL import Image, ImageFilter, ImageEnhance
from pathlib import Path
from typing import Tuple, Optional


class ImageProcessor:
    """Classe para processamento de imagens"""
    
    @staticmethod
    def resize_image(image_path: str, width: int, height: int, maintain_aspect: bool = True) -> Optional[str]:
        """
        Redimensiona uma imagem
        
        Args:
            image_path: Caminho da imagem original
            width: Largura desejada
            height: Altura desejada
            maintain_aspect: Se deve manter proporção original
            
        Returns:
            Caminho da imagem redimensionada ou None em caso de erro
        """
        try:
            img = Image.open(image_path)
            
            if maintain_aspect:
                img.thumbnail((width, height), Image.Resampling.LANCZOS)
            else:
                img = img.resize((width, height), Image.Resampling.LANCZOS)
            
            # Salvar com sufixo _resized
            path = Path(image_path)
            output_path = path.parent / f"{path.stem}_resized{path.suffix}"
            
            img.save(output_path, quality=95, optimize=True)
            return str(output_path)
            
        except Exception as e:
            print(f"Erro ao redimensionar imagem: {e}")
            return None
    
    @staticmethod
    def create_thumbnail(image_path: str, size: int = 256) -> Optional[str]:
        """
        Cria miniatura quadrada de uma imagem
        
        Args:
            image_path: Caminho da imagem original
            size: Tamanho do lado da miniatura (quadrada)
            
        Returns:
            Caminho da miniatura ou None em caso de erro
        """
        try:
            img = Image.open(image_path)
            
            # Converter para RGB se necessário
            if img.mode in ('RGBA', 'LA', 'P'):
                background = Image.new('RGB', img.size, (255, 255, 255))
                if img.mode == 'P':
                    img = img.convert('RGBA')
                background.paste(img, mask=img.split()[-1] if 'A' in img.mode else None)
                img = background
            
            # Calcular crop para tornar quadrado
            width, height = img.size
            
            if width > height:
                left = (width - height) // 2
                top = 0
                right = left + height
                bottom = height
            else:
                left = 0
                top = (height - width) // 2
                right = width
                bottom = top + width
            
            img = img.crop((left, top, right, bottom))
            img = img.resize((size, size), Image.Resampling.LANCZOS)
            
            # Salvar
            path = Path(image_path)
            output_path = path.parent / f"{path.stem}_thumb{path.suffix}"
            
            img.save(output_path, quality=90, optimize=True)
            return str(output_path)
            
        except Exception as e:
            print(f"Erro ao criar miniatura: {e}")
            return None
    
    @staticmethod
    def apply_blur(image_path: str, radius: int = 10) -> Optional[str]:
        """
        Aplica efeito de desfoque na imagem
        
        Args:
            image_path: Caminho da imagem original
            radius: Intensidade do desfoque
            
        Returns:
            Caminho da imagem processada ou None em caso de erro
        """
        try:
            img = Image.open(image_path)
            img_blurred = img.filter(ImageFilter.GaussianBlur(radius))
            
            path = Path(image_path)
            output_path = path.parent / f"{path.stem}_blur{path.suffix}"
            
            img_blurred.save(output_path, quality=90)
            return str(output_path)
            
        except Exception as e:
            print(f"Erro ao aplicar desfoque: {e}")
            return None
    
    @staticmethod
    def adjust_brightness(image_path: str, factor: float = 1.5) -> Optional[str]:
        """
        Ajusta brilho da imagem
        
        Args:
            image_path: Caminho da imagem original
            factor: Fator de brilho (1.0 = original, >1.0 = mais brilho)
            
        Returns:
            Caminho da imagem processada ou None em caso de erro
        """
        try:
            img = Image.open(image_path)
            enhancer = ImageEnhance.Brightness(img)
            img_enhanced = enhancer.enhance(factor)
            
            path = Path(image_path)
            output_path = path.parent / f"{path.stem}_bright{path.suffix}"
            
            img_enhanced.save(output_path, quality=95)
            return str(output_path)
            
        except Exception as e:
            print(f"Erro ao ajustar brilho: {e}")
            return None
    
    @staticmethod
    def get_dominant_color(image_path: str) -> Optional[Tuple[int, int, int]]:
        """
        Extrai cor dominante da imagem
        
        Args:
            image_path: Caminho da imagem
            
        Returns:
            Tupla RGB da cor dominante ou None em caso de erro
        """
        try:
            img = Image.open(image_path)
            img = img.convert('RGB')
            img = img.resize((150, 150))
            
            pixels = list(img.getdata())
            
            # Contar cores mais frequentes
            color_count = {}
            for pixel in pixels:
                if pixel in color_count:
                    color_count[pixel] += 1
                else:
                    color_count[pixel] = 1
            
            # Retornar cor mais frequente
            dominant_color = max(color_count, key=color_count.get)
            return dominant_color
            
        except Exception as e:
            print(f"Erro ao extrair cor dominante: {e}")
            return None