"""
오목 게임의 주요 Game 클래스 - 게임 상태 및 로직 관리
"""

import pygame
import time
from utils.constants import BLACK_STONE, WHITE_STONE, EMPTY, WINDOW_WIDTH, WINDOW_HEIGHT
from game.board import Board
from game.player import HumanPlayer, RandomAIPlayer, RuleBasedAIPlayer

class Game:
    """
    게임 상태 및 로직을 관리하는 클래스
    """
    def __init__(self, display):
        """
        게임 초기화
        
        Args:
            display (pygame.Surface): 그림을 그릴 화면
        """
        self.display = display
        self.board = Board()
        self.players = {
            BLACK_STONE: None,
            WHITE_STONE: None
        }
        self.game_mode = None
        self.paused = False
        self.game_over_time = None
        self.status_message = ""
        self.ai_thinking = False
        self.ai_move_time = 0
        
    def setup_players(self, game_mode, player_type=None, ai_level=None):
        """
        게임 모드에 따라 플레이어 설정
        
        Args:
            game_mode (str): 게임 모드 ("human_vs_human", "human_vs_ai", "ai_vs_ai")
            player_type (int, optional): 인간 플레이어가 선택한 돌 종류 (BLACK_STONE 또는 WHITE_STONE)
            ai_level (int, optional): AI 레벨 (0: 랜덤, 1: 규칙 기반)
        """
        self.game_mode = game_mode

        if ai_level is None:
            ai_level = 1

        if game_mode == "human_vs_human":
            self.players[BLACK_STONE] = HumanPlayer(BLACK_STONE, "플레이어 1 (흑)")
            self.players[WHITE_STONE] = HumanPlayer(WHITE_STONE, "플레이어 2 (백)")
            
        elif game_mode == "human_vs_ai":
            human_stone = player_type or BLACK_STONE
            ai_stone = WHITE_STONE if human_stone == BLACK_STONE else BLACK_STONE
            
            self.players[human_stone] = HumanPlayer(human_stone)

            if ai_level == 0:
                self.players[ai_stone] = RandomAIPlayer(ai_stone)
            else:
                self.players[ai_stone] = RuleBasedAIPlayer(ai_stone)
                
        elif game_mode == "ai_vs_ai":
            if ai_level == 0:
                self.players[BLACK_STONE] = RandomAIPlayer(BLACK_STONE)
                self.players[WHITE_STONE] = RandomAIPlayer(WHITE_STONE)
            else:
                self.players[BLACK_STONE] = RuleBasedAIPlayer(BLACK_STONE)
                self.players[WHITE_STONE] = RuleBasedAIPlayer(WHITE_STONE)
        
        self.reset_game()
    
    def reset_game(self):
        """
        게임을 초기 상태로 리셋
        """
        self.board.reset()
        if self.players[BLACK_STONE] and isinstance(self.players[BLACK_STONE], HumanPlayer):
            self.players[BLACK_STONE].reset_move()
        if self.players[WHITE_STONE] and isinstance(self.players[WHITE_STONE], HumanPlayer):
            self.players[WHITE_STONE].reset_move()
        self.paused = False
        self.game_over_time = None
        self.status_message = "게임 시작! 흑돌 차례입니다."
        self.ai_thinking = False
    
    def handle_click(self, pos):
        """
        마우스 클릭 처리
        
        Args:
            pos (tuple): 클릭한 위치의 (x, y) 좌표
            
        Returns:
            bool: 클릭이 처리되었는지 여부
        """
        if self.paused or self.ai_thinking:
            return False

        current_player = self.board.current_player
        if not isinstance(self.players[current_player], HumanPlayer):
            return False

        board_pos = self.board.get_board_position(pos, self.display)
        if board_pos is None:
            return False

        x, y = board_pos
        if self.board.place_stone(x, y):
            self.players[current_player].reset_move()

            if self.board.game_over:
                self.game_over()
            else:
                next_player = self.players[self.board.current_player]
                self.status_message = f"{next_player.name} 차례입니다."
            
            return True
            
        return False
    
    def update(self, events):
        """
        게임 상태 업데이트
        
        Args:
            events (list): pygame 이벤트 리스트
        """
        if self.paused:
            return

        if self.board.game_over:
            if self.game_over_time is None:
                self.game_over_time = time.time()
            return

        current_player = self.players[self.board.current_player]

        if not isinstance(current_player, HumanPlayer):
            if self.ai_thinking:
                if time.time() - self.ai_move_time > 0.5:
                    self.ai_thinking = False
                    ai_move = current_player.get_move(self.board)
                    
                    if ai_move:
                        x, y = ai_move
                        if self.board.place_stone(x, y):
                            if self.board.game_over:
                                self.game_over()
                            else:
                                next_player = self.players[self.board.current_player]
                                self.status_message = f"{next_player.name} 차례입니다."
            else:
                self.ai_thinking = True
                self.ai_move_time = time.time()
                self.status_message = f"{current_player.name}가 생각 중..."
        
        else:
            for event in events:
                if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                    self.handle_click(event.pos)
    
    def draw(self):
        """
        게임 화면 그리기
        """
        self.display.fill((222, 184, 135))

        self.board.draw(self.display)

        font = pygame.font.SysFont('malgungothic', 20)
        text = font.render(self.status_message, True, (0, 0, 0))
        text_rect = text.get_rect(center=(WINDOW_WIDTH // 2, 30))
        self.display.blit(text, text_rect)

        black_player = self.players[BLACK_STONE]
        white_player = self.players[WHITE_STONE]
        
        if black_player and white_player:
            black_text = font.render(f"흑돌: {black_player.name}", True, (0, 0, 0))
            black_rect = black_text.get_rect(midleft=(50, WINDOW_HEIGHT - 30))
            self.display.blit(black_text, black_rect)

            white_text = font.render(f"백돌: {white_player.name}", True, (0, 0, 0))
            white_rect = white_text.get_rect(midright=(WINDOW_WIDTH - 50, WINDOW_HEIGHT - 30))
            self.display.blit(white_text, white_rect)
 
            current_player = self.players[self.board.current_player]
            if not self.board.game_over:
                if self.board.current_player == BLACK_STONE:
                    pygame.draw.circle(self.display, (0, 0, 0), (35, WINDOW_HEIGHT - 30), 10)
                else:
                    pygame.draw.circle(self.display, (0, 0, 0), (WINDOW_WIDTH - 35, WINDOW_HEIGHT - 30), 10)
                    pygame.draw.circle(self.display, (255, 255, 255), (WINDOW_WIDTH - 35, WINDOW_HEIGHT - 30), 9)
    
    def game_over(self):
        """
        게임 종료 처리
        """
        if self.board.winner == EMPTY:
            self.status_message = "무승부입니다!"
        else:
            winner = self.players[self.board.winner]
            self.status_message = f"{winner.name} 승리!" 