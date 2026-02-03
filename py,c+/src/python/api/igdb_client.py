"""
Cliente para a API do IGDB (Internet Game Database)
Busca metadados, capas e screenshots de jogos
"""

import requests
import json
from typing import Optional, Dict, List
from datetime import datetime, timedelta
import re

from core.config import config


class IGDBClient:
    """Cliente para comunicação com a API do IGDB"""
    
    BASE_URL = "https://api.igdb.com/v4"
    
    def __init__(self):
        self.client_id = config.get('igdb_client_id', '')
        self.client_secret = config.get('igdb_client_secret', '')
        self.access_token = None
        self.token_expires_at = None
    
    def _get_access_token(self) -> bool:
        """Obtém token de acesso OAuth"""
        # Recarregar credenciais sempre (permitir trocar via UI sem reiniciar)
        current_id = config.get('igdb_client_id', '')
        current_secret = config.get('igdb_client_secret', '')
        if current_id != self.client_id or current_secret != self.client_secret:
            self.client_id = current_id
            self.client_secret = current_secret
            # Invalidar token antigo se as credenciais mudaram
            self.access_token = None
            self.token_expires_at = None
        
        if not self.client_id or not self.client_secret:
            print("Credenciais IGDB não configuradas")
            return False
        
        # Verificar se token ainda é válido
        if self.access_token and self.token_expires_at:
            if datetime.now() < self.token_expires_at:
                return True
        
        # Obter novo token
        try:
            url = "https://id.twitch.tv/oauth2/token"
            params = {
                'client_id': self.client_id,
                'client_secret': self.client_secret,
                'grant_type': 'client_credentials'
            }
            
            response = requests.post(url, params=params)
            
            if response.status_code == 200:
                data = response.json()
                self.access_token = data['access_token']
                expires_in = data.get('expires_in', 3600)
                self.token_expires_at = datetime.now() + timedelta(seconds=expires_in - 60)
                return True
            else:
                print(f"Erro ao obter token: {response.status_code}")
                return False
                
        except Exception as e:
            print(f"Erro ao autenticar com IGDB: {e}")
            return False
    
    def _make_request(self, endpoint: str, query: str) -> Optional[List[Dict]]:
        """Faz requisição à API do IGDB"""
        if not self._get_access_token():
            return None
        
        try:
            url = f"{self.BASE_URL}/{endpoint}"
            headers = {
                'Client-ID': self.client_id,
                'Authorization': f'Bearer {self.access_token}',
                'Content-Type': 'text/plain',
                'Accept': 'application/json'
            }
            
            response = requests.post(url, headers=headers, data=query)
            
            if response.status_code == 200:
                return response.json()
            else:
                print(f"Erro na requisição: {response.status_code} - {response.text}")
                return None
                
        except Exception as e:
            print(f"Erro ao fazer requisição IGDB: {e}")
            return None
    
    def _clean_game_name(self, name: str) -> str:
        """Limpa nome do jogo para melhorar busca"""
        # Remover extensões e caminhos
        name = name.replace('.exe', '')
        
        # Remover padrões comuns
        patterns_to_remove = [
            r'\(.*?\)',  # Parênteses
            r'\[.*?\]',  # Colchetes
            r'_',        # Underscores
            r'-',        # Hífens no final
            r'\.exe$',
            r'game$',
            r'launcher$'
        ]
        
        for pattern in patterns_to_remove:
            name = re.sub(pattern, ' ', name, flags=re.IGNORECASE)
        
        # Limpar espaços extras
        name = ' '.join(name.split())
        
        return name.strip()
    
    def search_game(self, game_name: str) -> Optional[Dict]:
        """
        Busca informações de um jogo pelo nome
        
        Returns:
            Dicionário com metadados do jogo ou None
        """
        clean_name = self._clean_game_name(game_name)
        
        # Primeira tentativa: busca direta
        query1 = f'''
        search "{clean_name}";
        fields name, summary, genres.name, involved_companies.company.name,
               first_release_date, rating, cover.url, screenshots.url;
        limit 1;
        '''
        results = self._make_request('games', query1)
        
        # Fallback 1: campos completos sem restrições
        if not results or len(results) == 0:
            query2 = f'''
            search "{clean_name}";
            fields *;
            limit 1;
            '''
            results = self._make_request('games', query2)
        
        # Fallback 2: regex-like onde nome contém termo, ordena por rating
        if not results or len(results) == 0:
            query3 = f'''
            fields name, summary, genres.name, involved_companies.company.name,
                   first_release_date, rating, cover.url, screenshots.url;
            where name ~ *"{clean_name}"*;
            sort rating desc;
            limit 1;
            '''
            results = self._make_request('games', query3)
        
        if results and len(results) > 0:
            game_data = results[0]
            
            # Processar dados
            processed = {
                'igdb_id': game_data.get('id'),
                'name': game_data.get('name'),
                'description': game_data.get('summary', ''),
                'genres': [],
                'developer': '',
                'release_date': '',
                'rating': game_data.get('rating'),
                'cover_url': '',
                'screenshot_urls': []
            }
            
            # Gêneros
            if 'genres' in game_data:
                processed['genres'] = [g['name'] for g in game_data['genres']]
            
            # Desenvolvedor
            if 'involved_companies' in game_data:
                companies = game_data['involved_companies']
                if companies:
                    processed['developer'] = companies[0].get('company', {}).get('name', '')
            
            # Data de lançamento
            if 'first_release_date' in game_data:
                timestamp = game_data['first_release_date']
                date = datetime.fromtimestamp(timestamp)
                processed['release_date'] = date.strftime('%Y-%m-%d')
            
            # Cover URL (converter para alta resolução)
            if 'cover' in game_data:
                url = game_data['cover'].get('url', '')
                if url:
                    # Converter para https e alta resolução
                    url = url.replace('//', 'https://').replace('t_thumb', 't_cover_big')
                    processed['cover_url'] = url
            
            # Screenshots
            if 'screenshots' in game_data:
                for screenshot in game_data['screenshots'][:4]:  # Máximo 4 screenshots
                    url = screenshot.get('url', '')
                    if url:
                        url = url.replace('//', 'https://').replace('t_thumb', 't_screenshot_big')
                        processed['screenshot_urls'].append(url)
            
            return processed
        
        return None


# Instância global
igdb = IGDBClient()
