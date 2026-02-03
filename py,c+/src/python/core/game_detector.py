"""
Módulo de detecção automática de jogos em pastas
Escaneia diretórios em busca de executáveis de jogos
"""

import os
from pathlib import Path
from typing import List, Dict, Set
import re

from core.database import db, Game


class GameDetector:
    """Detecta executáveis de jogos em pastas especificadas"""
    
    # Padrões comuns de executáveis de jogos
    GAME_PATTERNS = [
        r'.*\.exe$',
    ]
    
    # Executáveis a ignorar (launchers, instaladores, etc)
    IGNORE_PATTERNS = [
        r'unins.*\.exe$',
        r'uninstall.*\.exe$',
        r'setup.*\.exe$',
        r'installer.*\.exe$',
        r'crash.*reporter.*\.exe$',
        r'unity.*crash.*handler.*\.exe$',
        r'ue.*crash.*reporter.*\.exe$',
        r'redist.*\.exe$',
        r'dotnet.*\.exe$',
        r'vcredist.*\.exe$',
        r'directx.*\.exe$',
        r'dxsetup.*\.exe$',
    ]
    
    def __init__(self):
        self.found_games: List[Dict[str, str]] = []
    
    def _should_ignore(self, filename: str) -> bool:
        """Verifica se executável deve ser ignorado"""
        filename_lower = filename.lower()
        
        for pattern in self.IGNORE_PATTERNS:
            if re.match(pattern, filename_lower):
                return True
        
        return False
    
    def _is_likely_game_exe(self, filepath: Path) -> bool:
        """Heurística para determinar se executável é um jogo"""
        filename = filepath.name.lower()
        
        # Ignorar se está em pastas específicas
        path_str = str(filepath).lower()
        ignore_folders = ['redist', 'redistrib', '_commonredist', 'directx', 
                         'vcredist', 'dotnet', 'support', 'extras']
        
        for folder in ignore_folders:
            if f'\\{folder}\\' in path_str or f'/{folder}/' in path_str:
                return False
        
        # Verificar tamanho mínimo (jogos geralmente são maiores que 1MB)
        try:
            size_mb = filepath.stat().st_size / (1024 * 1024)
            if size_mb < 1:
                return False
        except:
            return False
        
        return not self._should_ignore(filename)
    
    def scan_folder(self, folder_path: str, recursive: bool = True) -> List[Dict[str, str]]:
        """
        Escaneia pasta em busca de executáveis de jogos
        
        Args:
            folder_path: Caminho da pasta para escanear
            recursive: Se deve escanear subpastas
            
        Returns:
            Lista de dicionários com informações dos jogos encontrados
        """
        folder = Path(folder_path)
        
        if not folder.exists() or not folder.is_dir():
            print(f"Pasta inválida: {folder_path}")
            return []
        
        found = []
        
        try:
            # Buscar executáveis
            if recursive:
                exe_files = folder.rglob('*.exe')
            else:
                exe_files = folder.glob('*.exe')
            
            for exe_file in exe_files:
                if self._is_likely_game_exe(exe_file):
                    # Usar o nome da pasta pai como nome do jogo
                    game_name = exe_file.parent.name
                    
                    # Se o exe está na raiz da pasta de scan, usar nome do exe
                    if exe_file.parent == folder:
                        game_name = exe_file.stem
                    
                    game_info = {
                        'name': game_name,
                        'exe_path': str(exe_file.absolute()),
                        'folder_path': str(exe_file.parent.absolute())
                    }
                    
                    found.append(game_info)
                    print(f"Jogo encontrado: {game_name} -> {exe_file.name}")
        
        except Exception as e:
            print(f"Erro ao escanear pasta {folder_path}: {e}")
        
        self.found_games = found
        return found
    
    def scan_multiple_folders(self, folder_paths: List[str]) -> List[Dict[str, str]]:
        """Escaneia múltiplas pastas"""
        all_found = []
        
        for folder_path in folder_paths:
            found = self.scan_folder(folder_path, recursive=True)
            all_found.extend(found)
        
        return all_found
    
    def add_found_games_to_db(self, game_list: List[Dict[str, str]] = None) -> List[int]:
        """
        Adiciona jogos encontrados ao banco de dados
        
        Returns:
            Lista de IDs dos jogos adicionados
        """
        if game_list is None:
            game_list = self.found_games
        
        added_ids = []
        
        for game_info in game_list:
            # Verificar se jogo já existe
            existing = db.get_game_by_exe_path(game_info['exe_path'])
            
            if not existing:
                game = db.add_game(
                    name=game_info['name'],
                    exe_path=game_info['exe_path'],
                    folder_path=game_info['folder_path']
                )
                
                if game:
                    added_ids.append(game.id)
                    print(f"Jogo adicionado ao banco: {game.name}")
            else:
                print(f"Jogo já existe no banco: {existing.name}")
        
        return added_ids


# Instância global
detector = GameDetector()