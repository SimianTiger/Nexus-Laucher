
import sys
import os
import asyncio

# Adicionar diretório src/python ao path
sys.path.append(os.path.join(os.getcwd(), 'src', 'python'))

from core.config import config
from api.igdb_client import igdb
from core.database import db

def test_igdb():
    print("=== Testando Configuração IGDB ===")
    print(f"Client ID: {config.get('igdb_client_id')}")
    print(f"Client Secret: {config.get('igdb_client_secret')}")
    
    print("\n1. Testando Autenticação...")
    if igdb._get_access_token():
        print("✅ Autenticação bem sucedida!")
        print(f"Token: {igdb.access_token[:10]}...")
    else:
        print("❌ Falha na autenticação.")
        return

    print("\n2. Buscando jogo 'Balatro'...")
    game_name = "Balatro"
    clean_name = igdb._clean_game_name(game_name)
    print(f"Nome limpo: '{clean_name}'")
    
    # Teste com query manual sem filtros
    query = f'search "{clean_name}"; fields *; limit 1;'
    print(f"Query manual: {query}")
    results = igdb._make_request('games', query)
    print(f"Resultados manuais: {results}")

    print("\n4. Testando search_game corrigido...")
    metadata = igdb.search_game(game_name)
    
    if metadata:
        print("✅ Jogo encontrado!")
        print(f"Nome: {metadata['name']}")
        print(f"ID IGDB: {metadata['igdb_id']}")
        print(f"Capa URL: {metadata['cover_url']}")
        print(f"Screenshots: {len(metadata['screenshot_urls'])}")
    else:
        print("❌ Jogo não encontrado.")
        
    print("\n3. Verificando jogos no banco...")
    games = db.get_all_games()
    for game in games:
        print(f"Jogo DB: {game.name} (ID: {game.id})")
        print(f"  Capa atual: {game.cover_path}")
        if game.name == "Balatro":
            print("  Tentando atualizar metadados deste jogo...")
            # Simulando o que o game_manager faria
            if metadata:
                 print(f"  --> Atualizaria capa para: {metadata['cover_url']}")

if __name__ == "__main__":
    test_igdb()
