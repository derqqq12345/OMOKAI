"""
오목 게임의 바둑판 클래스와 관련 로직
"""

import numpy as np
import pygame
from utils.constants import (
    BOARD_SIZE, CELL_SIZE, BOARD_PADDING, 
    BLACK, WHITE, BROWN, DARK_BROWN, 
    EMPTY, BLACK_STONE, WHITE_STONE,
    STONE_RADIUS
)

class Board:
    """
    오목판 클래스: 오목판의 상태를 관리하고 승패를 판정
    """
    def __init__(self):
        # 바둑판 초기화 (0: 빈칸, 1: 흑돌, 2: 백돌)
        self.grid = np.zeros((BOARD_SIZE, BOARD_SIZE), dtype=int)
        self.current_player = BLACK_STONE
        self.game_over = False
        self.winner = None
        self.last_move = None
        self.move_history = []  # 착수 기록 (x, y, player)
        
    def reset(self):
        """
        오목판을 초기 상태로 리셋
        """
        self.grid.fill(EMPTY)
        self.current_player = BLACK_STONE
        self.game_over = False
        self.winner = None
        self.last_move = None
        self.move_history.clear()
        
    def place_stone(self, x, y):
        """
        특정 위치에 돌을 놓고 게임 상태를 업데이트
        
        Args:
            x (int): 가로 좌표 (0부터 시작)
            y (int): 세로 좌표 (0부터 시작)
            
        Returns:
            bool: 돌을 놓는데 성공했는지 여부
        """
        if self.game_over or self.grid[y][x] != EMPTY:
            return False

        self.grid[y][x] = self.current_player
        self.last_move = (x, y)
        self.move_history.append((x, y, self.current_player))

        if self._check_win(x, y, self.current_player):
            self.game_over = True
            self.winner = self.current_player
        elif not np.any(self.grid == EMPTY):
            self.game_over = True
            self.winner = EMPTY

        self.current_player = WHITE_STONE if self.current_player == BLACK_STONE else BLACK_STONE
        
        return True
        
    def _check_win(self, x, y, player):
        """
        특정 위치에 놓인 돌로 인한 승리 여부 체크
        
        Args:
            x (int): 가로 좌표
            y (int): 세로 좌표
            player (int): 플레이어 식별자 (BLACK_STONE 또는 WHITE_STONE)
            
        Returns:
            bool: 승리 여부
        """
        directions = [
            [(1, 0), (-1, 0)],   # 가로
            [(0, 1), (0, -1)],   # 세로
            [(1, 1), (-1, -1)],  # 대각선1 (↗↙)
            [(1, -1), (-1, 1)]   # 대각선2 (↘↖)
        ]
        
        for dir_pair in directions:
            count = 1 

            for dx, dy in dir_pair:
                nx, ny = x, y

                for _ in range(4):
                    nx += dx
                    ny += dy

                    if (nx < 0 or nx >= BOARD_SIZE or 
                        ny < 0 or ny >= BOARD_SIZE or 
                        self.grid[ny][nx] != player):
                        break
                        
                    count += 1

            if count >= 5:
                return True
                
        return False
        
    def get_valid_moves(self):
        """
        현재 놓을 수 있는 모든 위치 반환
        
        Returns:
            list: (x, y) 좌표 리스트
        """
        if self.game_over:
            return []
            
        valid_moves = []
        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                if self.grid[y][x] == EMPTY:
                    valid_moves.append((x, y))
        return valid_moves
        
    def get_state(self):
        """
        현재 게임 상태를 반환 (AI 학습 등에 사용)
        
        Returns:
            dict: 현재 상태 정보
        """
        return {
            'grid': self.grid.copy(),
            'current_player': self.current_player,
            'game_over': self.game_over,
            'winner': self.winner,
            'last_move': self.last_move,
            'move_history': self.move_history.copy()
        }
        
    def load_state(self, state):
        """
        저장된 게임 상태 불러오기
        
        Args:
            state (dict): 불러올 게임 상태
        """
        self.grid = state['grid'].copy()
        self.current_player = state['current_player']
        self.game_over = state['game_over']
        self.winner = state['winner']
        self.last_move = state['last_move']
        self.move_history = state['move_history'].copy()
    
    def draw(self, surface):
        """
        현재 오목판 상태를 화면에 그리기
        
        Args:
            surface (pygame.Surface): 그릴 화면
        """
        board_width = BOARD_SIZE * CELL_SIZE
        board_height = BOARD_SIZE * CELL_SIZE

        start_x = (surface.get_width() - board_width) // 2
        start_y = (surface.get_height() - board_height) // 2

        pygame.draw.rect(
            surface, 
            BROWN, 
            (start_x - BOARD_PADDING, 
             start_y - BOARD_PADDING, 
             board_width + BOARD_PADDING * 2, 
             board_height + BOARD_PADDING * 2)
        )

        for i in range(BOARD_SIZE):
            pygame.draw.line(
                surface,
                BLACK,
                (start_x, start_y + i * CELL_SIZE),
                (start_x + board_width - CELL_SIZE, start_y + i * CELL_SIZE),
                1
            )

            pygame.draw.line(
                surface,
                BLACK,
                (start_x + i * CELL_SIZE, start_y),
                (start_x + i * CELL_SIZE, start_y + board_height - CELL_SIZE),
                1
            )

        star_points = [
            (3, 3), (3, BOARD_SIZE-4), 
            (BOARD_SIZE-4, 3), (BOARD_SIZE-4, BOARD_SIZE-4),
            (BOARD_SIZE//2, BOARD_SIZE//2)
        ]
        
        for x, y in star_points:
            pygame.draw.circle(
                surface,
                BLACK,
                (start_x + x * CELL_SIZE, start_y + y * CELL_SIZE),
                4
            )

        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                if self.grid[y][x] != EMPTY:
                    color = BLACK if self.grid[y][x] == BLACK_STONE else WHITE
                    pygame.draw.circle(
                        surface,
                        color,
                        (start_x + x * CELL_SIZE, start_y + y * CELL_SIZE),
                        STONE_RADIUS
                    )

                    if self.last_move and self.last_move == (x, y):
                        mark_color = WHITE if self.grid[y][x] == BLACK_STONE else BLACK
                        pygame.draw.circle(
                            surface,
                            mark_color,
                            (start_x + x * CELL_SIZE, start_y + y * CELL_SIZE),
                            3
                        )
    
    def get_board_position(self, mouse_pos, surface):
        """
        마우스 위치를 바둑판 좌표로 변환
        
        Args:
            mouse_pos (tuple): (x, y) 마우스 위치
            surface (pygame.Surface): 현재 화면
            
        Returns:
            tuple: (x, y) 바둑판 좌표 또는 None (바둑판 밖인 경우)
        """
        board_width = BOARD_SIZE * CELL_SIZE
        board_height = BOARD_SIZE * CELL_SIZE

        start_x = (surface.get_width() - board_width) // 2
        start_y = (surface.get_height() - board_height) // 2

        x = round((mouse_pos[0] - start_x) / CELL_SIZE)
        y = round((mouse_pos[1] - start_y) / CELL_SIZE)

        if 0 <= x < BOARD_SIZE and 0 <= y < BOARD_SIZE:
            return (x, y)
        return None
        
    def get_game_result(self):
        """
        게임 결과 반환
        
        Returns:
            str: 게임 결과 메시지
        """
        if not self.game_over:
            return "게임 진행 중"
            
        if self.winner == EMPTY:
            return "무승부"
        elif self.winner == BLACK_STONE:
            return "흑돌 승리!"
        else:
            return "백돌 승리!" 