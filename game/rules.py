"""
오목 게임 규칙 관련 모듈
향후 추가될 수 있는 다양한 규칙 변형을 위한 기반
"""

import numpy as np
from utils.constants import EMPTY, BLACK_STONE, WHITE_STONE, BOARD_SIZE

class GameRules:
    """
    오목 게임 규칙 클래스
    현재는 기본 오목 규칙만 구현
    """
    
    @staticmethod
    def is_valid_move(board, x, y):
        """
        유효한 수인지 확인
        
        Args:
            board: 게임 보드 객체
            x (int): 가로 좌표
            y (int): 세로 좌표
            
        Returns:
            bool: 유효한 수 여부
        """
        if (board.game_over or 
            x < 0 or x >= BOARD_SIZE or 
            y < 0 or y >= BOARD_SIZE or 
            board.grid[y][x] != EMPTY):
            return False
        
        return True
    
    @staticmethod
    def get_next_player(current_player):
        """
        다음 플레이어 반환
        
        Args:
            current_player (int): 현재 플레이어
            
        Returns:
            int: 다음 플레이어
        """
        return WHITE_STONE if current_player == BLACK_STONE else BLACK_STONE
    
    @staticmethod
    def get_winner_name(winner):
        """
        승자 이름 반환
        
        Args:
            winner (int): 승자 코드
            
        Returns:
            str: 승자 이름
        """
        if winner == BLACK_STONE:
            return "흑돌"
        elif winner == WHITE_STONE:
            return "백돌"
        else:
            return "무승부"
            
    @staticmethod
    def evaluate_board(board, player):
        """
        보드 상태 평가 (AI에서 사용)
        
        Args:
            board: 게임 보드 객체
            player (int): 평가 대상 플레이어
            
        Returns:
            float: 보드 상태 점수 (높을수록 유리)
        """
        grid = board.grid
        opponent = WHITE_STONE if player == BLACK_STONE else BLACK_STONE

        if board.winner == player:
            return 1000
        elif board.winner == opponent:
            return -1000
        elif board.winner == EMPTY and board.game_over:
            return 0
            
        score = 0
        
        # 방향 패턴
        directions = [
            (1, 0),   # 가로
            (0, 1),   # 세로
            (1, 1),   # 대각선1
            (1, -1)   # 대각선2
        ]

        for y in range(BOARD_SIZE):
            for x in range(BOARD_SIZE):
                for dx, dy in directions:
                    if (x + 4*dx >= BOARD_SIZE or x + 4*dx < 0 or 
                        y + 4*dy >= BOARD_SIZE or y + 4*dy < 0):
                        continue

                    pattern = [grid[y+i*dy][x+i*dx] for i in range(5)]

                    my_stones = pattern.count(player)
                    empty = pattern.count(EMPTY)

                    if my_stones + empty == 5:
                        if my_stones == 4:
                            score += 100  # 하나
                        elif my_stones == 3:
                            score += 10   # 두 개
                        elif my_stones == 2:
                            score += 3    # 세 개
                        elif my_stones == 1:
                            score += 1    # 네 개

                    opp_stones = pattern.count(opponent)

                    if opp_stones + empty == 5 and my_stones == 0:
                        if opp_stones == 4:
                            score -= 80 
                        elif opp_stones == 3:
                            score -= 8
                        elif opp_stones == 2:
                            score -= 2
        
        return score 