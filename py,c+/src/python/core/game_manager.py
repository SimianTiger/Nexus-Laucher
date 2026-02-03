"""
Gerenciador central de jogos
Coordena detecção, metadados, lançamento e estatísticas
"""

import json
from typing import Optional, List, Dict
from pathlib import Path
import asyncio
import subprocess
import os
import platform

from .database import db, Game
from .game_detector import detector
from core.config import config
from api.igdb_client import igdb
from api.image_downloader import image_dl

# Import do módulo C++ será feito dinamicamente
try:
    import game_launcher_native
    HAS_NATIVE_MODULE = True
except ImportError:
    # Tenta importar do diretório build se não encontrar no path padrão
    import sys
    # Adiciona caminhos possíveis onde o pyd pode estar
    possible_paths = [
        os.path.abspath(os.path.join(os.path.dirname(__file__), '../../cpp/build')),
        os.path.abspath(os.path.join(os.path.dirname(__file__), '..')),
    ]
    
    found = False
    for p in possible_paths:
        if os.path.exists(p):
            sys.path.append(p)
            try:
                import game_launcher_native
                HAS_NATIVE_MODULE = True
                found = True
                print(f"Módulo nativo carregado de: {p}")
                break
            except ImportError:
                pass
            finally:
                sys.path.remove(p)
    
    if not found:
        HAS_NATIVE_MODULE = False
        print("Módulo nativo C++ não disponível. Usando fallback Python.")


class GameManager:
    """Gerenciador central de todas as operações com jogos"""
    
    def __init__(self):
        self.current_launcher = None
        self.current_session_id = None
        self.games_cache: Dict[int, Game] = {}
    
    async def scan_and_add_games(self, folders: List[str]) -> int:
        """
        Escaneia pastas e adiciona jogos ao banco
        
        Returns:
            Número de novos jogos adicionados
        """
        found_games = detector.scan_multiple_folders(folders)
        added_ids = detector.add_found_games_to_db(found_games)
        
        # Atualizar cache
        self.refresh_games_cache()
        
        # Buscar metadados automaticamente se configurado
        client_id = config.get('igdb_client_id')
        client_secret = config.get('igdb_client_secret')
        
        if client_id and client_secret and added_ids:
            print(f"Buscando metadados para {len(added_ids)} novos jogos...")
            for game_id in added_ids:
                await self.fetch_game_metadata(game_id)
        
        return len(added_ids)
    
    async def fetch_game_metadata(self, game_id: int) -> bool:
        """
        Busca metadados online para um jogo e atualiza no banco
        
        Returns:
            True se metadados foram encontrados e salvos
        """
        game = db.get_game_by_id(game_id)
        
        if not game:
            return False
        
        # Buscar no IGDB
        metadata = igdb.search_game(game.name)
        
        if not metadata:
            print(f"Metadados não encontrados para: {game.name}")
            return False
        
        # Download de capa
        cover_path = None
        if metadata.get('cover_url'):
            cover_path = image_dl.download_cover(metadata['cover_url'], game_id)
        
        # Download de screenshots
        screenshot_paths = []
        if metadata.get('screenshot_urls'):
            screenshot_paths = image_dl.download_screenshots(
                metadata['screenshot_urls'], 
                game_id
            )
        
        # Atualizar banco de dados
        update_data = {
            'name': metadata.get('name', game.name),
            'description': metadata.get('description', ''),
            'genre': ', '.join(metadata.get('genres', [])),
            'developer': metadata.get('developer', ''),
            'release_date': metadata.get('release_date', ''),
            'rating': metadata.get('rating'),
            'igdb_id': metadata.get('igdb_id'),
            'cover_path': cover_path,
            'screenshots_paths': json.dumps(screenshot_paths)
        }
        
        success = db.update_game(game_id, **update_data)
        
        if success:
            self.refresh_games_cache()
        
        return success
    
    def launch_game(self, game_id: int) -> bool:
        """
        Lança um jogo usando o módulo C++ ou fallback Python
        
        Returns:
            True se jogo foi lançado com sucesso
        """
        game = db.get_game_by_id(game_id)
        
        if not game:
            print(f"Jogo não encontrado: {game_id}")
            return False
            
        if not os.path.exists(game.exe_path):
            print(f"Executável não encontrado: {game.exe_path}")
            return False

        # Criar sessão no banco
        session = db.create_session(game_id)
        if session:
            self.current_session_id = session.id
        
        # Tentar usar módulo nativo se disponível
        if HAS_NATIVE_MODULE:
            try:
                # Criar launcher nativo
                self.current_launcher = game_launcher_native.GameLauncher()
                
                # Configurar callbacks
                def on_started():
                    print(f"Jogo iniciado (Nativo): {game.name}")
                
                def on_closed(metrics):
                    print(f"Jogo fechado (Nativo): {game.name}")
                    self._finalize_session(metrics)
                
                self.current_launcher.set_on_game_started(on_started)
                self.current_launcher.set_on_game_closed(on_closed)
                
                # Lançar jogo
                success = self.current_launcher.launch_game(game.exe_path)
                if success:
                    return True
                else:
                    print("Falha ao lançar com módulo nativo. Tentando fallback...")
            except Exception as e:
                print(f"Erro no módulo nativo: {e}. Tentando fallback...")
        
        # Fallback Python
        try:
            print(f"Iniciando via Python fallback: {game.exe_path}")
            working_dir = os.path.dirname(game.exe_path)
            
            # Usar start para não bloquear e permitir que o jogo gerencie sua janela
            if platform.system() == "Windows":
                # os.startfile é a melhor opção no Windows pois lida com UAC e associações
                os.startfile(game.exe_path, cwd=working_dir)
                
                # Alternativa com subprocess se startfile falhar ou para mais controle:
                # subprocess.Popen([game.exe_path], cwd=working_dir, creationflags=subprocess.DETACHED_PROCESS)
            else:
                subprocess.Popen([game.exe_path], cwd=working_dir)
            
            print(f"Jogo iniciado (Fallback): {game.name}")
            
            # Como não temos monitoramento no fallback, finalizamos a sessão imediatamente
            # ou deixamos aberta até o launcher fechar (simplificação)
            if self.current_session_id:
                # Sem métricas reais
                db.end_session(self.current_session_id, {'avg_cpu': 0, 'avg_ram': 0})
                self.current_session_id = None
                
            return True
            
        except Exception as e:
            print(f"Erro ao lançar jogo (Fallback): {e}")
            return False
    
    def _finalize_session(self, metrics):
        """Finaliza sessão de jogo com métricas"""
        if not self.current_session_id:
            return
        
        metrics_dict = {
            'avg_cpu': metrics.cpu_usage,
            'avg_ram': metrics.ram_usage_mb,
            'peak_ram': metrics.peak_ram_mb
        }
        
        db.end_session(self.current_session_id, metrics_dict)
        self.current_session_id = None
        self.current_launcher = None
    
    def get_all_games(self, include_hidden: bool = False) -> List[Game]:
        """Retorna todos os jogos"""
        return db.get_all_games(include_hidden)
    
    def refresh_games_cache(self):
        """Atualiza cache de jogos em memória"""
        games = self.get_all_games()
        self.games_cache = {game.id: game for game in games}
    
    def update_game_info(self, game_id: int, **kwargs) -> bool:
        """Atualiza informações de um jogo"""
        success = db.update_game(game_id, **kwargs)
        
        if success:
            self.refresh_games_cache()
        
        return success
    
    def delete_game(self, game_id: int) -> bool:
        """Remove jogo do banco"""
        success = db.delete_game(game_id)
        
        if success and game_id in self.games_cache:
            del self.games_cache[game_id]
        
        return success


# Instância global
game_manager = GameManager()