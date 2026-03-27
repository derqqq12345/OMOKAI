"""
오목 게임의 플레이어 클래스 (인간 플레이어, AI 플레이어)
"""

import abc
import random
import time
from utils.constants import BLACK_STONE, WHITE_STONE

class Player(abc.ABC):
    """
    플레이어 추상 기본 클래스
    """
    def __init__(self, stone_type):
        """
        플레이어 초기화
        
        Args:
            stone_type (int): 플레이어의 돌 종류 (BLACK_STONE 또는 WHITE_STONE)
        """
        self.stone_type = stone_type
        self.name = "Player"
    
    @abc.abstractmethod
    def get_move(self, board):
        """
        다음 수를 결정
        
        Args:
            board (Board): 현재 게임판 상태
            
        Returns:
            tuple: (x, y) 좌표
        """
        pass

class HumanPlayer(Player):
    """
    인간 플레이어 클래스
    """
    def __init__(self, stone_type, name=None):
        """
        인간 플레이어 초기화
        
        Args:
            stone_type (int): 플레이어의 돌 종류 (BLACK_STONE 또는 WHITE_STONE)
            name (str, optional): 플레이어 이름
        """
        super().__init__(stone_type)
        self.name = name or ("흑돌 플레이어" if stone_type == BLACK_STONE else "백돌 플레이어")
        self.selected_move = None
    
    def get_move(self, board):
        """
        사용자가 선택한 위치 반환
        
        Args:
            board (Board): 현재 게임판 상태
            
        Returns:
            tuple: (x, y) 좌표 또는 None (아직 선택하지 않은 경우)
        """
        return self.selected_move
    
    def set_move(self, pos):
        """
        선택한 위치 설정
        
        Args:
            pos (tuple): (x, y) 좌표
        """
        self.selected_move = pos
    
    def reset_move(self):
        """
        선택한 위치 초기화
        """
        self.selected_move = None

class RandomAIPlayer(Player):
    """
    랜덤으로 수를 두는 기본 AI 플레이어
    """
    def __init__(self, stone_type):
        """
        랜덤 AI 플레이어 초기화
        
        Args:
            stone_type (int): 플레이어의 돌 종류 (BLACK_STONE 또는 WHITE_STONE)
        """
        super().__init__(stone_type)
        self.name = "랜덤 AI"
        self.level = 0
    
    def get_move(self, board):
        """
        랜덤한 유효한 위치 반환
        
        Args:
            board (Board): 현재 게임판 상태
            
        Returns:
            tuple: (x, y) 좌표
        """
        time.sleep(0.5)

        valid_moves = board.get_valid_moves()
        if not valid_moves:
            return None
        
        return random.choice(valid_moves)

class RuleBasedAIPlayer(Player):
    """
    기본적인 규칙 기반 AI 플레이어
    """
    def __init__(self, stone_type):
        """
        규칙 기반 AI 플레이어 초기화
        
        Args:
            stone_type (int): 플레이어의 돌 종류 (BLACK_STONE 또는 WHITE_STONE)
        """
        super().__init__(stone_type)
        self.name = "초보 AI"
        self.level = 1
        self.opponent_stone = WHITE_STONE if stone_type == BLACK_STONE else BLACK_STONE
    
    def get_move(self, board):
        """
        규칙에 따라 다음 수를 결정
        
        Args:
            board (Board): 현재 게임판 상태
            
        Returns:
            tuple: (x, y) 좌표
        """
        time.sleep(1.0)
        
        valid_moves = board.get_valid_moves()
        if not valid_moves:
            return None

        for x, y in valid_moves:
            board_copy = board.grid.copy()
            board_copy[y][x] = self.stone_type

            if self._check_five_in_a_row(board_copy, x, y, self.stone_type):
                return (x, y)

        for x, y in valid_moves:
            board_copy = board.grid.copy()
            board_copy[y][x] = self.opponent_stone

            if self._check_five_in_a_row(board_copy, x, y, self.opponent_stone):
                return (x, y)

        for x, y in valid_moves:
            board_copy = board.grid.copy()
            board_copy[y][x] = self.stone_type

            if self._check_open_four(board_copy, x, y, self.stone_type):
                return (x, y)

        for x, y in valid_moves:
            board_copy = board.grid.copy()
            board_copy[y][x] = self.opponent_stone

            if self._check_open_four(board_copy, x, y, self.opponent_stone):
                return (x, y)

        return self._get_weighted_move(board)
    
    def _check_five_in_a_row(self, grid, x, y, stone_type):
        """
        특정 위치에 돌을 놓았을 때 5개 연속이 되는지 확인
        
        Args:
            grid (numpy.ndarray): 현재 게임판 상태
            x (int): 가로 좌표
            y (int): 세로 좌표
            stone_type (int): 확인할 돌 종류
            
        Returns:
            bool: 5개 연속 여부
        """
        directions = [
            [(1, 0), (-1, 0)],   # 가로
            [(0, 1), (0, -1)],   # 세로
            [(1, 1), (-1, -1)],  # 대각선1
            [(1, -1), (-1, 1)]   # 대각선2
        ]
        
        for dir_pair in directions:
            count = 1 
            
            for dx, dy in dir_pair:
                nx, ny = x, y
                
                for _ in range(4):
                    nx += dx
                    ny += dy
                    
                    if (nx < 0 or nx >= len(grid[0]) or 
                        ny < 0 or ny >= len(grid) or 
                        grid[ny][nx] != stone_type):
                        break
                        
                    count += 1
            
            if count >= 5:
                return True
                
        return False
    
    def _check_open_four(self, grid, x, y, stone_type):
        """
        특정 위치에 돌을 놓았을 때 열린 4가 되는지 확인
        (양쪽이 열려있어 다음 수에 5개를 만들 수 있는 상태)
        
        Args:
            grid (numpy.ndarray): 현재 게임판 상태
            x (int): 가로 좌표
            y (int): 세로 좌표
            stone_type (int): 확인할 돌 종류
            
        Returns:
            bool: 열린 4 여부
        """
        directions = [
            [(1, 0), (-1, 0)],   # 가로
            [(0, 1), (0, -1)],   # 세로
            [(1, 1), (-1, -1)],  # 대각선1
            [(1, -1), (-1, 1)]   # 대각선2
        ]
        
        for dir_pair in directions:
            stones_count = 1 
            open_ends = 0
            
            for dx, dy in dir_pair:
                nx, ny = x, y

                for _ in range(4):
                    nx += dx
                    ny += dy
                    
                    if nx < 0 or nx >= len(grid[0]) or ny < 0 or ny >= len(grid):
                        break
                        
                    if grid[ny][nx] == stone_type:
                        stones_count += 1
                    elif grid[ny][nx] == 0:
                        open_ends += 1
                        break
                    else:
                        break

            if stones_count == 4 and open_ends == 2:
                return True
                
        return False
    
    def _get_weighted_move(self, board):
        """
        가중치 기반으로 다음 수를 결정
        
        Args:
            board (Board): 현재 게임판 상태
            
        Returns:
            tuple: (x, y) 좌표
        """
        valid_moves = board.get_valid_moves()
        if not valid_moves:
            return None

        if len(board.move_history) < 4:
            center = len(board.grid) // 2
            center_moves = []
            for x, y in valid_moves:
                if abs(x - center) <= 3 and abs(y - center) <= 3:
                    center_moves.append((x, y))
            if center_moves:
                return random.choice(center_moves)

        move_weights = {}
        for x, y in valid_moves:
            weight = 0

            center = len(board.grid) // 2
            distance_from_center = abs(x - center) + abs(y - center)
            weight += (10 - distance_from_center) * 2

            for dx in range(-2, 3):
                for dy in range(-2, 3):
                    nx, ny = x + dx, y + dy
                    if 0 <= nx < len(board.grid[0]) and 0 <= ny < len(board.grid):
                        if board.grid[ny][nx] != 0:
                            distance = max(abs(dx), abs(dy))
                            if distance == 1:
                                weight += 8
                            else:
                                weight += 4 - distance
            
            move_weights[(x, y)] = weight

        best_weight = max(move_weights.values())
        best_moves = [move for move, weight in move_weights.items() if weight == best_weight]
        return random.choice(best_moves) 