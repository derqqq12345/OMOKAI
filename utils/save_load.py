"""
게임 저장 및 불러오기 관련 기능
"""

import os
import json
import datetime
from utils.constants import GAME_SETTINGS_PATH

def save_game_state(board, players, game_mode, file_path=None):
    """
    현재 게임 상태 저장
    
    Args:
        board: 게임 보드 객체
        players (dict): 플레이어 정보
        game_mode (str): 현재 게임 모드
        file_path (str, optional): 저장할 파일 경로 (기본값: None)
        
    Returns:
        str: 저장된 파일 경로
    """
    data_dir = os.path.dirname(GAME_SETTINGS_PATH)
    os.makedirs(data_dir, exist_ok=True)

    if file_path is None:
        timestamp = datetime.datetime.now().strftime("%Y%m%d_%H%M%S")
        file_path = os.path.join(data_dir, f"game_save_{timestamp}.json")

    state = board.get_state()

    grid_list = state['grid'].tolist()
 
    player_info = {}
    for stone_type, player in players.items():
        if player:
            player_info[str(stone_type)] = {
                'name': player.name,
                'is_ai': not player.__class__.__name__ == 'HumanPlayer',
                'level': getattr(player, 'level', 0) if hasattr(player, 'level') else 0
            }

    save_data = {
        'game_mode': game_mode,
        'grid': grid_list,
        'current_player': state['current_player'],
        'game_over': state['game_over'],
        'winner': state['winner'],
        'last_move': state['last_move'],
        'move_history': state['move_history'],
        'players': player_info,
        'timestamp': datetime.datetime.now().isoformat()
    }

    with open(file_path, 'w', encoding='utf-8') as f:
        json.dump(save_data, f, indent=2)
    
    return file_path

def load_game_state(file_path):
    """
    저장된 게임 상태 불러오기
    
    Args:
        file_path (str): 불러올 파일 경로
        
    Returns:
        dict: 불러온 게임 상태 정보
    """
    try:
        with open(file_path, 'r', encoding='utf-8') as f:
            save_data = json.load(f)

        import numpy as np
        save_data['grid'] = np.array(save_data['grid'])
        
        return save_data
    except Exception as e:
        print(f"게임 불러오기 실패: {e}")
        return None

def save_settings(settings):
    """
    게임 설정 저장
    
    Args:
        settings (dict): 저장할 설정 정보
    """
    os.makedirs(os.path.dirname(GAME_SETTINGS_PATH), exist_ok=True)

    with open(GAME_SETTINGS_PATH, 'w', encoding='utf-8') as f:
        json.dump(settings, f, indent=2)

def load_settings():
    """
    게임 설정 불러오기
    
    Returns:
        dict: 불러온 설정 정보 또는 기본 설정
    """
    try:
        if os.path.exists(GAME_SETTINGS_PATH):
            with open(GAME_SETTINGS_PATH, 'r', encoding='utf-8') as f:
                return json.load(f)
    except Exception as e:
        print(f"설정 불러오기 실패: {e}")

    return {
        'ai_level': 1,
        'player_stone': 1,  # BLACK_STONE
        'sound_enabled': True,
        'last_game_mode': 'human_vs_human'
    }

def get_saved_games():
    """
    저장된 게임 목록 가져오기
    
    Returns:
        list: 저장된 게임 파일 경로 리스트
    """
    data_dir = os.path.dirname(GAME_SETTINGS_PATH)
    if not os.path.exists(data_dir):
        return []

    game_files = []
    for filename in os.listdir(data_dir):
        if filename.startswith("game_save_") and filename.endswith(".json"):
            filepath = os.path.join(data_dir, filename)

            try:
                with open(filepath, 'r', encoding='utf-8') as f:
                    save_data = json.load(f)
                
                timestamp = save_data.get('timestamp', 'Unknown')
                game_mode = save_data.get('game_mode', 'Unknown')
                
                game_files.append({
                    'path': filepath,
                    'filename': filename,
                    'timestamp': timestamp,
                    'game_mode': game_mode
                })
            except:
                game_files.append({
                    'path': filepath,
                    'filename': filename,
                    'timestamp': 'Unknown',
                    'game_mode': 'Unknown'
                })

    game_files.sort(key=lambda x: x['timestamp'], reverse=True)
    
    return game_files 