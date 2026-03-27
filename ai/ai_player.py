"""
학습 가능한 AI 플레이어 구현
"""

import random
import time
import numpy as np
from game.player import Player
from utils.constants import BLACK_STONE, WHITE_STONE, EMPTY, BOARD_SIZE

class LearningAIPlayer(Player):
    """
    강화학습을 통해 학습 가능한 AI 플레이어
    """
    def __init__(self, stone_type, model=None, exploration_rate=0.1):
        """
        학습 AI 플레이어 초기화
        
        Args:
            stone_type (int): 플레이어의 돌 종류 (BLACK_STONE 또는 WHITE_STONE)
            model: 학습 모델 (QTable 또는 신경망)
            exploration_rate (float): 탐험 비율 (0~1)
        """
        super().__init__(stone_type)
        self.name = "학습형 AI"
        self.level = 2
        self.exploration_rate = exploration_rate
        self.model = model or QTable()
        self.last_state = None
        self.last_action = None
    
    def get_move(self, board):
        """
        학습된 모델을 기반으로 다음 수 결정
        
        Args:
            board: 현재 게임판 상태
            
        Returns:
            tuple: (x, y) 좌표
        """
        time.sleep(1.0)
        
        valid_moves = board.get_valid_moves()
        if not valid_moves:
            return None

        state = self._get_state_representation(board)
        self.last_state = state

        if random.random() < self.exploration_rate:
            action = random.choice(valid_moves)
        else:
            q_values = [self.model.get_q_value(state, move) for move in valid_moves]
            max_q = max(q_values)
            best_actions = [move for i, move in enumerate(valid_moves) if q_values[i] == max_q]
            action = random.choice(best_actions)
        
        self.last_action = action
        return action
    
    def update_q_value(self, reward, new_state=None, done=False):
        """
        경험을 바탕으로 Q값 업데이트
        
        Args:
            reward (float): 보상값
            new_state: 다음 상태
            done (bool): 게임 종료 여부
        """
        if self.last_state is not None and self.last_action is not None:
            self.model.update(self.last_state, self.last_action, reward, new_state, done)
    
    def _get_state_representation(self, board):
        """
        보드 상태를 표현 (압축된 형태)
        
        Args:
            board: 게임 보드
        
        Returns:
            tuple: 상태 표현 (해싱 가능한 형태)
        """
        state_str = ""
        for row in board.grid:
            for cell in row:
                state_str += str(cell)
        
        return state_str
    
    def save_model(self, path):
        """
        모델 저장
        
        Args:
            path (str): 저장 경로
        """
        self.model.save(path)
    
    def load_model(self, path):
        """
        모델 로드
        
        Args:
            path (str): 로드할 모델 경로
            
        Returns:
            bool: 로드 성공 여부
        """
        try:
            self.model.load(path)
            return True
        except Exception as e:
            print(f"모델 로드 실패: {e}")
            return False


class QTable:
    """
    Q-Table 구현
    """
    def __init__(self, learning_rate=0.1, discount_factor=0.95):
        """
        Q-Table 초기화
        
        Args:
            learning_rate (float): 학습률
            discount_factor (float): 할인율
        """
        self.q_table = {}  # state_action -> q_value
        self.learning_rate = learning_rate
        self.discount_factor = discount_factor
    
    def get_q_value(self, state, action):
        """
        주어진 상태와 행동에 대한 Q값 반환
        
        Args:
            state: 상태
            action: 행동
            
        Returns:
            float: Q값
        """
        return self.q_table.get((state, action), 0.0)
    
    def update(self, state, action, reward, next_state, done):
        """
        Q값 업데이트
        
        Args:
            state: 현재 상태
            action: 현재 행동
            reward (float): 보상
            next_state: 다음 상태
            done (bool): 종료 여부
        """
        old_q = self.get_q_value(state, action)
        
        if done:
            next_max_q = 0
        else:
            possible_actions = self._get_possible_actions(next_state)
            next_q_values = [self.get_q_value(next_state, a) for a in possible_actions]
            next_max_q = max(next_q_values) if next_q_values else 0

        new_q = old_q + self.learning_rate * (reward + self.discount_factor * next_max_q - old_q)
        self.q_table[(state, action)] = new_q
    
    def _get_possible_actions(self, state):
        """
        주어진 상태에서 가능한 모든 행동 반환
        
        Args:
            state: 상태
            
        Returns:
            list: 가능한 행동 리스트
        """
        actions = []
        
        if len(state) == BOARD_SIZE * BOARD_SIZE:
            for y in range(BOARD_SIZE):
                for x in range(BOARD_SIZE):
                    idx = y * BOARD_SIZE + x
                    if state[idx] == '0':
                        actions.append((x, y))
        
        return actions
    
    def save(self, path):
        """
        Q-Table 저장
        
        Args:
            path (str): 저장 경로
        """
        import json

        serializable_q_table = {}
        for (state, action), value in self.q_table.items():
            key = f"{state}:{action[0]},{action[1]}"
            serializable_q_table[key] = value
        
        with open(path, 'w', encoding='utf-8') as f:
            json.dump({
                'q_table': serializable_q_table,
                'learning_rate': self.learning_rate,
                'discount_factor': self.discount_factor
            }, f)
    
    def load(self, path):
        """
        Q-Table 로드
        
        Args:
            path (str): 로드할 파일 경로
        """
        import json
        
        with open(path, 'r', encoding='utf-8') as f:
            data = json.load(f)

        self.learning_rate = data.get('learning_rate', 0.1)
        self.discount_factor = data.get('discount_factor', 0.95)

        serialized_q_table = data.get('q_table', {})
        self.q_table = {}
        
        for key, value in serialized_q_table.items():
            state_str, action_str = key.split(':')
            action_x, action_y = map(int, action_str.split(','))

            self.q_table[(state_str, (action_x, action_y))] = value 