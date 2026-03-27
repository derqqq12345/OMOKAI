"""
게임 플레이 화면 클래스
"""

import pygame
import time
from utils.constants import BLACK, WHITE, WINDOW_WIDTH, WINDOW_HEIGHT, BACKGROUND_COLOR, BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_PADDING
from game.game import Game
from ui.button import Button
from game.player import HumanPlayer, RandomAIPlayer, RuleBasedAIPlayer
from ai.ai_player import LearningAIPlayer
from ai.learning import AITrainer

class GameScreen:
    """
    게임 화면 관리 클래스
    """
    def __init__(self, display, game_mode, player_stone=1, ai_level=1, return_callback=None):
        """
        게임 화면 초기화
        
        Args:
            display (pygame.Surface): 그릴 화면
            game_mode (str): 게임 모드 ("human_vs_human", "human_vs_ai", "ai_vs_ai")
            player_stone (int, optional): 플레이어 돌 종류
            ai_level (int, optional): AI 레벨
            return_callback (function, optional): 메뉴로 돌아가는 콜백
        """
        self.display = display
        self.game_mode = game_mode
        self.player_stone = player_stone
        self.ai_level = ai_level
        self.return_callback = return_callback

        self.game = Game(display)
        self.setup_game()

        self.font = pygame.font.SysFont('malgungothic', 20)

        self.buttons = [
            Button(
                WINDOW_WIDTH // 2 - BUTTON_WIDTH//2 - BUTTON_PADDING//2, 
                WINDOW_HEIGHT - 50,
                BUTTON_WIDTH//2, 
                BUTTON_HEIGHT,
                "다시 시작", 
                self.restart_game,
                self.font
            ),
            Button(
                WINDOW_WIDTH // 2 + BUTTON_PADDING//2, 
                WINDOW_HEIGHT - 50,
                BUTTON_WIDTH//2, 
                BUTTON_HEIGHT,
                "메뉴로", 
                self.return_to_menu,
                self.font
            )
        ]

        self.game_end_time = None
    
    def setup_game(self):
        """
        게임 모드와 플레이어 설정
        """
        if self.ai_level == 2:
            try:
                trainer = AITrainer()
                if trainer.load_model():
                    ai_player = trainer.get_trained_player(
                        1 if self.player_stone == 2 else 2
                    )
                else:
                    ai_player = RuleBasedAIPlayer(1 if self.player_stone == 2 else 2)
            except:
                ai_player = RuleBasedAIPlayer(1 if self.player_stone == 2 else 2)

        self.game.setup_players(
            self.game_mode,
            self.player_stone,
            self.ai_level
        )
    
    def restart_game(self):
        """
        게임 다시 시작
        """
        self.game.reset_game()
        self.game_end_time = None
    
    def return_to_menu(self):
        """
        메인 메뉴로 돌아가기
        """
        if self.return_callback:
            self.return_callback()
    
    def update(self, events):
        """
        게임 화면 상태 업데이트
        
        Args:
            events (list): pygame 이벤트 리스트
        """
        if self.game.board.game_over and self.game_end_time is None:
            self.game_end_time = time.time()
        
        if self.game_end_time and time.time() - self.game_end_time > 5:
            if self.return_callback:
                self.return_callback()
                return

        for event in events:
            if event.type == pygame.KEYDOWN:
                if event.key == pygame.K_ESCAPE:
                    self.return_to_menu()
                    return

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for button in self.buttons:
                    if button.is_clicked(event.pos):
                        button.action()
                        return

        self.game.update(events)
    
    def draw(self):
        """
        게임 화면 그리기
        """
        self.display.fill(BACKGROUND_COLOR)

        self.game.draw()
 
        for button in self.buttons:
            button.draw(self.display)

        if self.game.board.game_over:
            result_text = self.game.status_message
            result_surf = self.font.render(result_text, True, BLACK)
            result_rect = result_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 90))
            self.display.blit(result_surf, result_rect)

            if self.game_end_time:
                time_left = int(5 - (time.time() - self.game_end_time))
                if time_left > 0:
                    timer_text = f"{time_left}초 후 메뉴로 돌아갑니다..."
                    timer_surf = self.font.render(timer_text, True, BLACK)
                    timer_rect = timer_surf.get_rect(center=(WINDOW_WIDTH // 2, WINDOW_HEIGHT - 20))
                    self.display.blit(timer_surf, timer_rect) 