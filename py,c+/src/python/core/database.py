"""
Módulo de persistência de dados usando SQLAlchemy
Define modelos e operações do banco de dados
"""

from datetime import datetime
from typing import List, Optional
from sqlalchemy import create_engine, Column, Integer, String, DateTime, Boolean, Float, Text
from sqlalchemy.ext.declarative import declarative_base
from sqlalchemy.orm import sessionmaker, Session
from pathlib import Path

from core.config import config

Base = declarative_base()


class Game(Base):
    """Modelo de dados para jogos"""
    __tablename__ = 'games'
    
    id = Column(Integer, primary_key=True)
    name = Column(String(255), nullable=False)
    exe_path = Column(String(500), nullable=False, unique=True)
    folder_path = Column(String(500), nullable=False)
    
    # Metadados do jogo
    description = Column(Text)
    genre = Column(String(100))
    developer = Column(String(100))
    release_date = Column(String(50))
    
    # Assets
    cover_path = Column(String(500))
    screenshots_paths = Column(Text)  # JSON array de paths
    
    # Estatísticas
    total_playtime_minutes = Column(Integer, default=0)
    last_played = Column(DateTime)
    times_played = Column(Integer, default=0)
    
    # Flags
    is_favorite = Column(Boolean, default=False)
    is_hidden = Column(Boolean, default=False)
    
    # IGDB metadata
    igdb_id = Column(Integer)
    rating = Column(Float)
    
    # Timestamps
    created_at = Column(DateTime, default=datetime.utcnow)
    updated_at = Column(DateTime, default=datetime.utcnow, onupdate=datetime.utcnow)
    
    def __repr__(self):
        return f"<Game(name='{self.name}', exe_path='{self.exe_path}')>"


class GameSession(Base):
    """Registra sessões de jogo para estatísticas"""
    __tablename__ = 'game_sessions'
    
    id = Column(Integer, primary_key=True)
    game_id = Column(Integer, nullable=False)
    started_at = Column(DateTime, nullable=False)
    ended_at = Column(DateTime)
    duration_minutes = Column(Integer)
    
    # Métricas
    avg_cpu_usage = Column(Float)
    avg_ram_usage_mb = Column(Float)
    peak_ram_usage_mb = Column(Float)


class DatabaseManager:
    """Gerenciador de operações do banco de dados"""
    
    def __init__(self):
        db_path = config.paths.DATABASE_PATH
        self.engine = create_engine(f'sqlite:///{db_path}', echo=False)
        Base.metadata.create_all(self.engine)
        self.SessionLocal = sessionmaker(bind=self.engine)
    
    def get_session(self) -> Session:
        """Retorna nova sessão do banco"""
        return self.SessionLocal()
    
    # ==================== GAMES CRUD ====================
    
    def add_game(self, name: str, exe_path: str, folder_path: str) -> Optional[Game]:
        """Adiciona novo jogo ao banco"""
        session = self.get_session()
        try:
            game = Game(
                name=name,
                exe_path=exe_path,
                folder_path=folder_path
            )
            session.add(game)
            session.commit()
            session.refresh(game)
            return game
        except Exception as e:
            session.rollback()
            print(f"Erro ao adicionar jogo: {e}")
            return None
        finally:
            session.close()
    
    def get_game_by_id(self, game_id: int) -> Optional[Game]:
        """Busca jogo por ID"""
        session = self.get_session()
        try:
            return session.query(Game).filter(Game.id == game_id).first()
        finally:
            session.close()
    
    def get_game_by_exe_path(self, exe_path: str) -> Optional[Game]:
        """Busca jogo por caminho do executável"""
        session = self.get_session()
        try:
            return session.query(Game).filter(Game.exe_path == exe_path).first()
        finally:
            session.close()
    
    def get_all_games(self, include_hidden: bool = False) -> List[Game]:
        """Retorna todos os jogos"""
        session = self.get_session()
        try:
            query = session.query(Game)
            if not include_hidden:
                query = query.filter(Game.is_hidden == False)
            return query.all()
        finally:
            session.close()
    
    def update_game(self, game_id: int, **kwargs) -> bool:
        """Atualiza dados de um jogo"""
        session = self.get_session()
        try:
            game = session.query(Game).filter(Game.id == game_id).first()
            if game:
                for key, value in kwargs.items():
                    if hasattr(game, key):
                        setattr(game, key, value)
                game.updated_at = datetime.utcnow()
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"Erro ao atualizar jogo: {e}")
            return False
        finally:
            session.close()
    
    def delete_game(self, game_id: int) -> bool:
        """Remove jogo do banco"""
        session = self.get_session()
        try:
            game = session.query(Game).filter(Game.id == game_id).first()
            if game:
                session.delete(game)
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"Erro ao deletar jogo: {e}")
            return False
        finally:
            session.close()
    
    # ==================== SESSIONS ====================
    
    def create_session(self, game_id: int) -> Optional[GameSession]:
        """Cria nova sessão de jogo"""
        session = self.get_session()
        try:
            game_session = GameSession(
                game_id=game_id,
                started_at=datetime.utcnow()
            )
            session.add(game_session)
            session.commit()
            session.refresh(game_session)
            return game_session
        except Exception as e:
            session.rollback()
            print(f"Erro ao criar sessão: {e}")
            return None
        finally:
            session.close()
    
    def end_session(self, session_id: int, metrics: dict) -> bool:
        """Finaliza sessão de jogo com métricas"""
        session = self.get_session()
        try:
            game_session = session.query(GameSession).filter(
                GameSession.id == session_id
            ).first()
            
            if game_session:
                game_session.ended_at = datetime.utcnow()
                duration = (game_session.ended_at - game_session.started_at).total_seconds() / 60
                game_session.duration_minutes = int(duration)
                game_session.avg_cpu_usage = metrics.get('avg_cpu')
                game_session.avg_ram_usage_mb = metrics.get('avg_ram')
                game_session.peak_ram_usage_mb = metrics.get('peak_ram')
                
                # Atualizar estatísticas do jogo
                game = session.query(Game).filter(Game.id == game_session.game_id).first()
                if game:
                    game.total_playtime_minutes += game_session.duration_minutes
                    game.last_played = game_session.ended_at
                    game.times_played += 1
                
                session.commit()
                return True
            return False
        except Exception as e:
            session.rollback()
            print(f"Erro ao finalizar sessão: {e}")
            return False
        finally:
            session.close()


# Instância global
db = DatabaseManager()