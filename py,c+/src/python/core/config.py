"""
Módulo de configuração global do Nexus Launcher
Gerencia settings, paths e constantes do sistema
"""

import json
import os
from pathlib import Path
from typing import Dict, Any
from dataclasses import dataclass, asdict


@dataclass
class AppPaths:
    """Paths principais da aplicação"""
    ROOT_DIR: Path
    DATA_DIR: Path
    CONFIG_DIR: Path
    COVERS_DIR: Path
    SCREENSHOTS_DIR: Path
    PROFILES_DIR: Path
    DATABASE_PATH: Path
    SETTINGS_PATH: Path
    
    @classmethod
    def initialize(cls) -> 'AppPaths':
        """Inicializa e cria diretórios necessários"""
        root = Path(__file__).parent.parent.parent.parent
        data_dir = root / "data"
        config_dir = root / "config"
        
        # Criar diretórios se não existirem
        paths = cls(
            ROOT_DIR=root,
            DATA_DIR=data_dir,
            CONFIG_DIR=config_dir,
            COVERS_DIR=data_dir / "covers",
            SCREENSHOTS_DIR=data_dir / "screenshots",
            PROFILES_DIR=data_dir / "profiles",
            DATABASE_PATH=data_dir / "games.db",
            SETTINGS_PATH=config_dir / "settings.json"
        )
        
        for path in [paths.DATA_DIR, paths.CONFIG_DIR, paths.COVERS_DIR, 
                     paths.SCREENSHOTS_DIR, paths.PROFILES_DIR]:
            path.mkdir(parents=True, exist_ok=True)
        
        return paths


class Config:
    """Gerenciador de configurações da aplicação"""
    
    DEFAULT_SETTINGS = {
        "theme": "vaporwave",
        "language": "pt-BR",
        "scan_folders": [],
        "auto_scan_on_startup": True,
        "igdb_client_id": "0k8q56impu7rrwmtab49o1qz9kqre3",
        "igdb_client_secret": "9rne65cz9j3d18p9y4eqkjjmm7tybo",
        "user_profile": {
            "name": "Gamer",
            "avatar_path": ""
        },
        "window": {
            "width": 1280,
            "height": 720,
            "maximized": False
        },
        "library": {
            "grid_columns": 4,
            "sort_by": "name",
            "show_hidden_games": False
        }
    }
    
    def __init__(self):
        self.paths = AppPaths.initialize()
        self.settings: Dict[str, Any] = self._load_settings()
    
    def _load_settings(self) -> Dict[str, Any]:
        """Carrega configurações do arquivo JSON"""
        if self.paths.SETTINGS_PATH.exists():
            try:
                with open(self.paths.SETTINGS_PATH, 'r', encoding='utf-8') as f:
                    loaded = json.load(f)
                    # Merge com defaults para garantir todas as chaves
                    return {**self.DEFAULT_SETTINGS, **loaded}
            except Exception as e:
                print(f"Erro ao carregar configurações: {e}")
                return self.DEFAULT_SETTINGS.copy()
        return self.DEFAULT_SETTINGS.copy()
    
    def save_settings(self) -> bool:
        """Salva configurações no arquivo JSON"""
        try:
            with open(self.paths.SETTINGS_PATH, 'w', encoding='utf-8') as f:
                json.dump(self.settings, f, indent=4, ensure_ascii=False)
            return True
        except Exception as e:
            print(f"Erro ao salvar configurações: {e}")
            return False
    
    def get(self, key: str, default: Any = None) -> Any:
        """Obtém valor de configuração usando notação de ponto"""
        keys = key.split('.')
        value = self.settings
        for k in keys:
            if isinstance(value, dict):
                value = value.get(k, default)
            else:
                return default
        return value
    
    def set(self, key: str, value: Any) -> None:
        """Define valor de configuração usando notação de ponto"""
        keys = key.split('.')
        target = self.settings
        for k in keys[:-1]:
            if k not in target:
                target[k] = {}
            target = target[k]
        target[keys[-1]] = value
        self.save_settings()


# Instância global
config = Config()