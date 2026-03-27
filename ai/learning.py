"""
AI 학습 관련 모듈
"""

import time
import os
import json
import sys
from game.board import Board
from ai.ai_player import LearningAIPlayer, QTable
from utils.constants import BLACK_STONE, WHITE_STONE, EMPTY, AI_DATA_PATH, LEARNING_RATE, DISCOUNT_FACTOR

class AITrainer:
    """
    AI 학습 관리 클래스
    """
    def __init__(self, callback=None):
        """
        AI 트레이너 초기화
        
        Args:
            callback (function, optional): 학습 과정 콜백 함수
        """
        self.model = QTable(LEARNING_RATE, DISCOUNT_FACTOR)
        self.black_player = LearningAIPlayer(BLACK_STONE, self.model)
        self.white_player = LearningAIPlayer(WHITE_STONE, self.model)
        self.board = Board()
        self.callback = callback
        self.training_stats = {
            'games_played': 0,
            'black_wins': 0,
            'white_wins': 0,
            'draws': 0,
            'avg_moves': 0,
            'total_moves': 0
        }
        self.stop_requested = False
    
    def train(self, num_episodes=100, exploration_rate=0.3):
        """
        AI 학습 수행
        
        Args:
            num_episodes (int): 학습할 게임 수
            exploration_rate (float): 탐험 비율
            
        Returns:
            dict: 학습 통계
        """
        self.black_player.exploration_rate = exploration_rate
        self.white_player.exploration_rate = exploration_rate
        self.stop_requested = False
        
        start_time = time.time()
        last_update_time = start_time
        
        print(f"\n[학습 시작] 총 {num_episodes}회 게임 진행...")
        
        for episode in range(num_episodes):
            if self.stop_requested:
                print(f"\n[학습 중단] {episode}회 완료 후 중단됨")
                break
            self.board.reset()
            moves_count = 0

            while not self.board.game_over:
                current_player = self.black_player if self.board.current_player == BLACK_STONE else self.white_player

                current_state = current_player._get_state_representation(self.board)
                
                # AI 다음 수
                move = current_player.get_move(self.board)
                
                if move:
                    x, y = move

                    self.board.place_stone(x, y)
                    moves_count += 1

                    reward = self._calculate_reward(current_player)

                    next_state = current_player._get_state_representation(self.board) if not self.board.game_over else None
                    
                    # Q값
                    current_player.update_q_value(reward, next_state, self.board.game_over)
                else:
                    self.board.game_over = True
                    self.board.winner = EMPTY

            self._update_stats(moves_count)

            current_time = time.time()
            elapsed_time = current_time - start_time

            if self.callback:
                self.callback(episode + 1, num_episodes, self.training_stats, elapsed_time)

            if (current_time - last_update_time >= 1.0) or ((episode + 1) % 25 == 0) or (episode == num_episodes - 1):
                progress = (episode + 1) / num_episodes * 100
                avg_time_per_episode = elapsed_time / (episode + 1)
                remaining_episodes = num_episodes - (episode + 1)
                estimated_time = avg_time_per_episode * remaining_episodes

                sys.stdout.write(f"\r[학습 진행] {episode + 1}/{num_episodes} ({progress:.1f}%) " +
                                 f"경과: {self._format_time(elapsed_time)} " +
                                 f"예상 남은 시간: {self._format_time(estimated_time)} " +
                                 f"흑승: {self.training_stats['black_wins']} " +
                                 f"백승: {self.training_stats['white_wins']} " +
                                 f"무: {self.training_stats['draws']}")
                sys.stdout.flush()
                last_update_time = current_time

        self._save_model()
        
        self.training_stats['avg_moves'] = self.training_stats['total_moves'] / (episode + 1) if episode >= 0 else 0

        print(f"\n\n[학습 완료] 총 {episode + 1}회 게임 진행 완료 (흑승: {self.training_stats['black_wins']}, 백승: {self.training_stats['white_wins']}, 무승부: {self.training_stats['draws']})")
        print(f"모델이 저장되었습니다: {AI_DATA_PATH}")
        
        return self.training_stats
    
    def stop_training(self):
        """
        학습 중단 요청
        """
        self.stop_requested = True
    
    def _calculate_reward(self, player):
        """
        현재 게임 상태에 따른 보상 계산
        
        Args:
            player (LearningAIPlayer): 현재 플레이어
            
        Returns:
            float: 보상값
        """
        if self.board.game_over:
            if self.board.winner == player.stone_type:
                return 1.0  # 승리
            elif self.board.winner == EMPTY:
                return 0.1  # 무승부
            else:
                return -1.0  # 패배

        x, y = self.board.last_move if self.board.last_move else (0, 0)
        consecutive_count = self._count_consecutive_stones(x, y, player.stone_type)
        
        if consecutive_count >= 3:
            return 0.3 * (consecutive_count - 2)  # 3개 연속: 0.3, 4개 연속: 0.6
        
        return 0.0  # 기본
    
    def _count_consecutive_stones(self, x, y, stone_type):
        """
        특정 위치에서 연속된 돌의 최대 수 계산
        
        Args:
            x (int): 가로 좌표
            y (int): 세로 좌표
            stone_type (int): 돌 종류
            
        Returns:
            int: 연속된 돌의 최대 수
        """
        if not self.board.last_move:
            return 0
            
        directions = [
            [(1, 0), (-1, 0)],   # 가로
            [(0, 1), (0, -1)],   # 세로
            [(1, 1), (-1, -1)],  # 대각선1
            [(1, -1), (-1, 1)]   # 대각선2
        ]
        
        max_count = 0
        
        for dir_pair in directions:
            count = 1  # 자기 자신(흑, 백)
            
            for dx, dy in dir_pair:
                nx, ny = x, y
                
                for _ in range(4):
                    nx += dx
                    ny += dy
                    
                    if (nx < 0 or nx >= len(self.board.grid[0]) or 
                        ny < 0 or ny >= len(self.board.grid) or 
                        self.board.grid[ny][nx] != stone_type):
                        break
                        
                    count += 1
            
            max_count = max(max_count, count)
        
        return max_count
    
    def _update_stats(self, moves_count):
        """
        게임 통계 업데이트
        
        Args:
            moves_count (int): 이번 게임의 수 개수
        """
        self.training_stats['games_played'] += 1
        self.training_stats['total_moves'] += moves_count
        
        if self.board.winner == BLACK_STONE:
            self.training_stats['black_wins'] += 1
        elif self.board.winner == WHITE_STONE:
            self.training_stats['white_wins'] += 1
        else:
            self.training_stats['draws'] += 1
    
    def _save_model(self):
        """
        학습된 모델 저장
        """
        os.makedirs(os.path.dirname(AI_DATA_PATH), exist_ok=True)

        self.model.save(AI_DATA_PATH)

        stats_path = os.path.join(os.path.dirname(AI_DATA_PATH), "training_stats.json")
        with open(stats_path, 'w', encoding='utf-8') as f:
            json.dump(self.training_stats, f, indent=2)
    
    def load_model(self):
        """
        저장된 모델 로드
        
        Returns:
            bool: 로드 성공 여부
        """
        try:
            self.model.load(AI_DATA_PATH)

            stats_path = os.path.join(os.path.dirname(AI_DATA_PATH), "training_stats.json")
            if os.path.exists(stats_path):
                with open(stats_path, 'r', encoding='utf-8') as f:
                    self.training_stats = json.load(f)
            
            return True
        except Exception as e:
            print(f"모델 로드 실패: {e}")
            return False
    
    def get_trained_player(self, stone_type, exploration_rate=0.0):
        """
        학습된 AI 플레이어 반환
        
        Args:
            stone_type (int): 돌 종류
            exploration_rate (float): 탐험 비율
            
        Returns:
            LearningAIPlayer: 학습된 AI 플레이어
        """
        player = LearningAIPlayer(stone_type, self.model, exploration_rate)
        
        games_played = self.training_stats.get('games_played', 0)
        if games_played > 1000:
            player.level = 4
            player.name = "마스터 AI"
        elif games_played > 500:
            player.level = 3
            player.name = "고급 AI"
        else:
            player.level = 2
            player.name = "학습형 AI"
            
        return player
        
    def _format_time(self, seconds):
        """
        시간을 읽기 쉬운 형식으로 변환
        
        Args:
            seconds (float): 초 단위 시간
            
        Returns:
            str: 포맷된 시간 문자열
        """
        minutes, seconds = divmod(int(seconds), 60)
        hours, minutes = divmod(minutes, 60)
        
        if hours > 0:
            return f"{hours}시간 {minutes}분 {seconds}초"
        elif minutes > 0:
            return f"{minutes}분 {seconds}초"
        else:
            return f"{seconds}초" 