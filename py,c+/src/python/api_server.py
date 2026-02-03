import sys
import json
import asyncio
import traceback
from pathlib import Path

# Add root to path
sys.path.insert(0, str(Path(__file__).parent.parent.parent))
sys.path.insert(0, str(Path(__file__).parent))

try:
    from core.game_manager import GameManager
    from core.database import db
    from core.config import config
    from core.game_detector import detector
except ImportError as e:
    sys.stderr.write(f"Import error: {e}\n")
    sys.stderr.write(f"Paths: {sys.path}\n")
    sys.exit(1)

# Initialize
game_manager = GameManager()

def json_serial(obj):
    """JSON serializer for objects not serializable by default json code"""
    from datetime import datetime
    if isinstance(obj, datetime):
        return obj.isoformat()
    if hasattr(obj, '__dict__'):
        return obj.__dict__
    return str(obj)

async def handle_command(cmd_name, args):
    if cmd_name == "get_games":
        games = db.get_all_games()
        # Convert SQLAlchemy objects to dicts
        result = []
        for g in games:
            d = {c.name: getattr(g, c.name) for c in g.__table__.columns}
            result.append(d)
        return result
        
    elif cmd_name == "scan_games":
        dirs = args.get('dirs', [])
        # Update config if these are new dirs?
        # For now just scan
        count = await game_manager.scan_and_add_games(dirs)
        
        # Add to config scan_folders if not there
        current_folders = config.get('scan_folders', [])
        changed = False
        for d in dirs:
            if d not in current_folders:
                current_folders.append(d)
                changed = True
        if changed:
            config.set('scan_folders', current_folders)
            
        return count
        
    elif cmd_name == "scan_games_files":
        files = args.get('files', [])
        added = 0
        found_games = []
        for f in files:
            p = Path(f)
            if detector._is_likely_game_exe(p):
                # Basic info construction
                found_games.append({
                    'name': p.stem.replace('_', ' ').title(),
                    'exe_path': str(p),
                    'folder_path': str(p.parent)
                })
        
        if found_games:
            added_ids = detector.add_found_games_to_db(found_games)
            added = len(added_ids)
            # Trigger metadata fetch
            for gid in added_ids:
                await game_manager.fetch_game_metadata(gid)
        
        return added

    elif cmd_name == "get_game_dirs":
        return config.get('scan_folders', [])

    elif cmd_name == "remove_game_dir":
        import os
        path = args.get('path')
        if path:
            current_folders = config.get('scan_folders', [])
            norm_target = os.path.normcase(os.path.normpath(path))
            new_list = []
            removed = False
            for p in current_folders:
                if os.path.normcase(os.path.normpath(p)) == norm_target:
                    removed = True
                    continue
                new_list.append(p)
            if removed:
                config.set('scan_folders', new_list)
                return True
        return False

    elif cmd_name == "launch_game":
        gid = args.get('id')
        exe = args.get('exe_path')
        if gid:
            ok = game_manager.launch_game(int(gid))
            return ok
        elif exe:
            game = db.get_game_by_exe_path(exe)
            if game:
                ok = game_manager.launch_game(game.id)
                return ok
        raise Exception("Parâmetros inválidos para launch_game")

    elif cmd_name == "update_metadata":
        games = db.get_all_games()
        for g in games:
            await game_manager.fetch_game_metadata(g.id)
        return True
    
    elif cmd_name == "get_igdb_credentials":
        return {
            "client_id": config.get('igdb_client_id'),
            "client_secret": config.get('igdb_client_secret'),
        }
    
    elif cmd_name == "set_igdb_credentials":
        cid = args.get('client_id') or ''
        sec = args.get('client_secret') or ''
        if cid:
            config.set('igdb_client_id', cid)
        if sec:
            config.set('igdb_client_secret', sec)
        return True
    
    elif cmd_name == "get_profile":
        return {
            "name": config.get('user_profile.name', 'Usuário'),
            "avatar_path": config.get('user_profile.avatar_path', '')
        }
    
    elif cmd_name == "set_profile_name":
        name = args.get('name') or ''
        if name.strip():
            config.set('user_profile.name', name.strip())
            return True
        return False

    else:
        raise Exception(f"Unknown command: {cmd_name}")

async def main():
    sys.stderr.write("API Server started\n")
    while True:
        try:
            line = await asyncio.get_event_loop().run_in_executor(None, sys.stdin.readline)
            if not line:
                break
            
            data = json.loads(line)
            req_id = data.get('id')
            cmd = data.get('cmd')
            args = data.get('args', {})
            
            try:
                result = await handle_command(cmd, args)
                response = {
                    "id": req_id,
                    "result": result,
                    "error": None
                }
            except Exception as e:
                # sys.stderr.write(f"Error handling {cmd}: {e}\n")
                # traceback.print_exc(file=sys.stderr)
                response = {
                    "id": req_id,
                    "result": None,
                    "error": str(e)
                }
            
            sys.stdout.write(json.dumps(response, default=json_serial) + "\n")
            sys.stdout.flush()
            
        except Exception as e:
            # Fatal error in loop
            err_resp = {"id": None, "error": f"Fatal loop error: {str(e)}"}
            sys.stdout.write(json.dumps(err_resp) + "\n")
            sys.stdout.flush()

if __name__ == "__main__":
    asyncio.run(main())
