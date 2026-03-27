"""
게임 UI에서 사용하는 버튼 클래스
"""

import pygame
from utils.constants import BLACK, WHITE, GRAY

class Button:
    """
    UI 버튼 구현
    """
    def __init__(self, x, y, width, height, text, action, font, selected=False):
        """
        버튼 초기화
        
        Args:
            x (int): 버튼 중심 x 좌표
            y (int): 버튼 중심 y 좌표
            width (int): 버튼 너비
            height (int): 버튼 높이
            text (str): 버튼 텍스트
            action (function): 클릭 시 실행할 함수
            font (pygame.font.Font): 텍스트 폰트
            selected (bool, optional): 선택 상태 여부
        """
        self.rect = pygame.Rect(x - width//2, y - height//2, width, height)
        self.text = text
        self.action = action
        self.font = font
        self.selected = selected
        self.hovered = False

        self.text_surf = self.font.render(text, True, BLACK)
        self.text_rect = self.text_surf.get_rect(center=self.rect.center)
    
    def is_clicked(self, pos):
        """
        특정 위치가 버튼 내부인지 확인
        
        Args:
            pos (tuple): 확인할 위치의 (x, y) 좌표
            
        Returns:
            bool: 클릭 여부
        """
        return self.rect.collidepoint(pos)
    
    def update(self, events):
        """
        버튼 상태 업데이트
        
        Args:
            events (list): pygame 이벤트 리스트
        """
        mouse_pos = pygame.mouse.get_pos()
        self.hovered = self.rect.collidepoint(mouse_pos)

        for event in events:
            if event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if self.hovered:
                    self.action()
    
    def draw(self, surface):
        """
        버튼 그리기
        
        Args:
            surface (pygame.Surface): 그릴 화면
        """
        if self.selected:
            color = (150, 200, 255)
            border_color = (100, 150, 255)
        elif self.hovered:
            color = (220, 220, 220)
            border_color = (180, 180, 180)
        else:
            color = WHITE
            border_color = GRAY

        pygame.draw.rect(surface, color, self.rect)

        pygame.draw.rect(surface, border_color, self.rect, 2)

        surface.blit(self.text_surf, self.text_rect) 