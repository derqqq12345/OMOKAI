"""
게임 메뉴 인터페이스 구현
"""

import pygame
import sys
from ui.button import Button
from ui.game_screen import GameScreen
from ui.training_screen import TrainingScreen
from utils.constants import WINDOW_WIDTH, WINDOW_HEIGHT, BLACK, WHITE, BACKGROUND_COLOR, BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_PADDING
from utils.save_load import load_settings, save_settings

class Menu:
    """
    게임 메인 메뉴 클래스
    """
    def __init__(self, display):
        """
        메뉴 초기화
        
        Args:
            display (pygame.Surface): 그림을 그릴 화면
        """
        self.display = display
        self.active_screen = None
        self.buttons = []
        self.settings = load_settings()

        self.title_font = pygame.font.SysFont('malgungothic', 50, bold=True)
        self.subtitle_font = pygame.font.SysFont('malgungothic', 24)
        self.button_font = pygame.font.SysFont('malgungothic', 20)

        self._create_main_menu_buttons()
    
    def _create_main_menu_buttons(self):
        """
        메인 메뉴 버튼 생성
        """
        center_x = WINDOW_WIDTH // 2
        start_y = WINDOW_HEIGHT // 2

        self.buttons = [
            Button(
                center_x, 
                start_y - BUTTON_HEIGHT - BUTTON_PADDING,
                BUTTON_WIDTH, 
                BUTTON_HEIGHT,
                "사람 vs 사람", 
                lambda: self._start_game("human_vs_human"),
                self.button_font
            ),
            Button(
                center_x, 
                start_y,
                BUTTON_WIDTH, 
                BUTTON_HEIGHT,
                "사람 vs AI", 
                lambda: self._show_ai_options(),
                self.button_font
            ),
            Button(
                center_x, 
                start_y + BUTTON_HEIGHT + BUTTON_PADDING,
                BUTTON_WIDTH, 
                BUTTON_HEIGHT,
                "AI 학습", 
                lambda: self._show_training_options(),
                self.button_font
            ),
            Button(
                center_x, 
                start_y + 2 * (BUTTON_HEIGHT + BUTTON_PADDING),
                BUTTON_WIDTH, 
                BUTTON_HEIGHT,
                "종료", 
                lambda: sys.exit(),
                self.button_font
            )
        ]
    
    def _create_ai_options_buttons(self):
        """
        AI 옵션 선택 버튼 생성
        """
        center_x = WINDOW_WIDTH // 2
        start_y = WINDOW_HEIGHT // 2 - BUTTON_HEIGHT
        
        selected_stone = self.settings.get('player_stone', 1)
        selected_level = self.settings.get('ai_level', 1)
        
        self.buttons = [

            Button(
                center_x - BUTTON_WIDTH // 2 - BUTTON_PADDING // 2, 
                start_y - BUTTON_HEIGHT - BUTTON_PADDING,
                BUTTON_WIDTH//2, 
                BUTTON_HEIGHT,
                "흑돌 선택",  
                lambda: self._select_stone(1),
                self.button_font,
                selected=selected_stone == 1
            ),
            Button(
                center_x + BUTTON_PADDING // 2, 
                start_y - BUTTON_HEIGHT - BUTTON_PADDING,
                BUTTON_WIDTH//2, 
                BUTTON_HEIGHT,
                "백돌 선택", 
                lambda: self._select_stone(2),
                self.button_font,
                selected=selected_stone == 2
            ),

            Button(
                center_x - BUTTON_WIDTH//2 - BUTTON_PADDING//2, 
                start_y,
                BUTTON_WIDTH//2, 
                BUTTON_HEIGHT,
                "AI 레벨: 초보", 
                lambda: self._select_ai_level(1),
                self.button_font,
                selected=selected_level == 1
            ),
            Button(
                center_x + BUTTON_PADDING//2, 
                start_y,
                BUTTON_WIDTH//2, 
                BUTTON_HEIGHT,
                "AI 레벨: 랜덤", 
                lambda: self._select_ai_level(0),
                self.button_font,
                selected=selected_level == 0
            ),

            Button(
                center_x, 
                start_y + BUTTON_HEIGHT + BUTTON_PADDING,
                BUTTON_WIDTH, 
                BUTTON_HEIGHT,
                "게임 시작", 
                lambda: self._start_game("human_vs_ai"),
                self.button_font
            ),
            Button(
                center_x, 
                start_y + 2 * (BUTTON_HEIGHT + BUTTON_PADDING),
                BUTTON_WIDTH, 
                BUTTON_HEIGHT,
                "뒤로 가기", 
                lambda: self._show_main_menu(),
                self.button_font
            )
        ]

        try:
            from ai.learning import AITrainer
            trainer = AITrainer()
            if trainer.load_model():

                self.buttons.insert(3, Button(
                    center_x - BUTTON_WIDTH // 2 - BUTTON_PADDING // 2, 
                    start_y + BUTTON_HEIGHT // 2 + BUTTON_PADDING // 4,
                    BUTTON_WIDTH//2, 
                    BUTTON_HEIGHT,
                    "AI 레벨: 학습됨", 
                    lambda: self._select_ai_level(2),
                    self.button_font,
                    selected=selected_level == 2
                ))
        except:
            pass
    
    def _create_training_options_buttons(self):
        """
        AI 학습 옵션 버튼 생성
        """
        center_x = WINDOW_WIDTH // 2
        start_y = WINDOW_HEIGHT // 2
        
        self.buttons = [
            Button(
                center_x, 
                start_y - BUTTON_HEIGHT - BUTTON_PADDING,
                BUTTON_WIDTH, 
                BUTTON_HEIGHT,
                "새로 학습", 
                lambda: self._start_training(False),
                self.button_font
            ),
            Button(
                center_x, 
                start_y,
                BUTTON_WIDTH, 
                BUTTON_HEIGHT,
                "이어서 학습", 
                lambda: self._start_training(True),
                self.button_font
            ),
            Button(
                center_x, 
                start_y + BUTTON_HEIGHT + BUTTON_PADDING,
                BUTTON_WIDTH, 
                BUTTON_HEIGHT,
                "AI vs AI 게임", 
                lambda: self._start_game("ai_vs_ai"),
                self.button_font
            ),
            Button(
                center_x, 
                start_y + 2 * (BUTTON_HEIGHT + BUTTON_PADDING),
                BUTTON_WIDTH, 
                BUTTON_HEIGHT,
                "뒤로 가기", 
                lambda: self._show_main_menu(),
                self.button_font
            )
        ]
    
    def _show_main_menu(self):
        """
        메인 메뉴 표시
        """
        self.active_screen = None
        self._create_main_menu_buttons()
    
    def _show_ai_options(self):
        """
        AI 옵션 메뉴 표시
        """
        self._create_ai_options_buttons()
    
    def _show_training_options(self):
        """
        AI 학습 옵션 메뉴 표시
        """
        self._create_training_options_buttons()
    
    def _select_stone(self, stone_type):
        """
        플레이어 돌 타입 선택
        
        Args:
            stone_type (int): 선택할 돌 타입 (1: 흑, 2: 백)
        """
        self.settings['player_stone'] = stone_type
        save_settings(self.settings)
        self._create_ai_options_buttons()
    
    def _select_ai_level(self, level):
        """
        AI 레벨 선택
        
        Args:
            level (int): 선택할 AI 레벨 (0: 랜덤, 1: 초보, 2: 학습된 AI)
        """
        self.settings['ai_level'] = level
        save_settings(self.settings)
        self._create_ai_options_buttons()
    
    def _start_game(self, game_mode):
        """
        게임 시작
        
        Args:
            game_mode (str): 게임 모드 ("human_vs_human", "human_vs_ai", "ai_vs_ai")
        """
        self.settings['last_game_mode'] = game_mode
        save_settings(self.settings)

        self.active_screen = GameScreen(
            self.display, 
            game_mode,
            self.settings.get('player_stone', 1),
            self.settings.get('ai_level', 1),
            self._show_main_menu
        )
    
    def _start_training(self, continue_training):
        """
        AI 학습 시작
        
        Args:
            continue_training (bool): 이전 학습 이어서 할지 여부
        """
        self.active_screen = TrainingScreen(
            self.display,
            continue_training,
            self._show_main_menu
        )
    
    def update(self, events):
        """
        메뉴 상태 업데이트
        
        Args:
            events (list): pygame 이벤트 리스트
        """

        if self.active_screen:
            self.active_screen.update(events)
            return

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                for button in self.buttons:
                    if button.is_clicked(event.pos):
                        button.action()
                        break
    
    def draw(self):
        """
        메뉴 화면 그리기
        """
        if self.active_screen:
            self.active_screen.draw()
            return
            
        self.display.fill(BACKGROUND_COLOR)
        
        title_text = self.title_font.render("오목AI", True, BLACK)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 100))
        self.display.blit(title_text, title_rect)
        
        subtitle_text = self.subtitle_font.render("오목 게임", True, BLACK)
        subtitle_rect = subtitle_text.get_rect(center=(WINDOW_WIDTH // 2, 150))
        self.display.blit(subtitle_text, subtitle_rect)
        
        for button in self.buttons:
            button.draw(self.display) 