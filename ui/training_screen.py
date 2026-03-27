"""
AI 학습 화면 클래스
"""

import pygame
import threading
import time
from utils.constants import BLACK, WHITE, WINDOW_WIDTH, WINDOW_HEIGHT, BACKGROUND_COLOR, BUTTON_WIDTH, BUTTON_HEIGHT, BUTTON_PADDING
from ui.button import Button
from ai.learning import AITrainer

class TrainingScreen:
    """
    AI 학습 화면 관리 클래스
    """
    def __init__(self, display, continue_training=False, return_callback=None):
        """
        학습 화면 초기화
        
        Args:
            display (pygame.Surface): 그릴 화면
            continue_training (bool): 이전 학습 이어하기 여부
            return_callback (function, optional): 메뉴로 돌아가는 콜백
        """
        self.display = display
        self.continue_training = continue_training
        self.return_callback = return_callback

        self.title_font = pygame.font.SysFont('malgungothic', 30, bold=True)
        self.font = pygame.font.SysFont('malgungothic', 20)

        self.episodes = 100 
        self.exploration_rate = 0.3 

        self.is_training = False
        self.trainer = AITrainer(self._training_callback)

        self.current_episode = 0
        self.total_episodes = 0
        self.stats = {
            'games_played': 0,
            'black_wins': 0,
            'white_wins': 0,
            'draws': 0,
            'avg_moves': 0,
            'total_moves': 0
        }
        self.elapsed_time = 0

        if continue_training:
            self.trainer.load_model()
            self.stats = self.trainer.training_stats.copy()

        self._create_buttons()

        self.last_ui_update = 0
    
    def _create_buttons(self):
        """
        버튼 생성
        """
        center_x = WINDOW_WIDTH // 2

        if not self.is_training:
            self.buttons = [
                Button(
                    center_x - BUTTON_WIDTH//2 - BUTTON_PADDING, 
                    WINDOW_HEIGHT - 180,
                    BUTTON_WIDTH//2, 
                    BUTTON_HEIGHT,
                    "100회 학습", 
                    lambda: self._start_training(100),
                    self.font
                ),
                Button(
                    center_x + BUTTON_PADDING, 
                    WINDOW_HEIGHT - 180,
                    BUTTON_WIDTH//2, 
                    BUTTON_HEIGHT,
                    "500회 학습", 
                    lambda: self._start_training(500),
                    self.font
                ),
                Button(
                    center_x - BUTTON_WIDTH//2 - BUTTON_PADDING, 
                    WINDOW_HEIGHT - 120,
                    BUTTON_WIDTH//2, 
                    BUTTON_HEIGHT,
                    "1000회 학습", 
                    lambda: self._start_training(1000),
                    self.font
                ),
                Button(
                    center_x + BUTTON_PADDING, 
                    WINDOW_HEIGHT - 120,
                    BUTTON_WIDTH//2, 
                    BUTTON_HEIGHT,
                    "5000회 학습", 
                    lambda: self._start_training(5000),
                    self.font
                ),
                Button(
                    center_x, 
                    WINDOW_HEIGHT - 60,
                    BUTTON_WIDTH, 
                    BUTTON_HEIGHT,
                    "메뉴로 돌아가기", 
                    self.return_to_menu,
                    self.font
                )
            ]
        else:
            self.buttons = [
                Button(
                    center_x, 
                    WINDOW_HEIGHT - 60,
                    BUTTON_WIDTH, 
                    BUTTON_HEIGHT,
                    "학습 중단", 
                    self._stop_training,
                    self.font
                )
            ]
    
    def _start_training(self, episodes):
        """
        AI 학습 시작
        
        Args:
            episodes (int): 학습할 에피소드 수
        """
        if self.is_training:
            return
            
        self.is_training = True
        self.total_episodes = episodes
        self.current_episode = 0

        self._create_buttons()

        self.last_ui_update = time.time()

        self.training_thread = threading.Thread(
            target=self._training_thread,
            args=(episodes, self.exploration_rate)
        )
        self.training_thread.daemon = True
        self.training_thread.start()
    
    def _training_thread(self, episodes, exploration_rate):
        """
        학습 스레드 함수
        
        Args:
            episodes (int): 학습할 에피소드 수
            exploration_rate (float): 탐험율
        """
        try:
            self.stats = self.trainer.train(episodes, exploration_rate)
        except Exception as e:
            print(f"학습 중 오류 발생: {e}")
        finally:
            self.is_training = False
            pygame.event.post(pygame.event.Event(pygame.USEREVENT, {'training_finished': True}))
    
    def _training_callback(self, current, total, stats, elapsed_time):
        """
        학습 진행상황 콜백
        
        Args:
            current (int): 현재 에피소드
            total (int): 전체 에피소드
            stats (dict): 현재 학습 통계
            elapsed_time (float): 경과 시간
        """
        self.current_episode = current
        self.stats = stats.copy()
        self.elapsed_time = elapsed_time
    
    def _stop_training(self):
        """
        학습 중단
        """
        if self.is_training:
            self.trainer.stop_training()
            self.status_message = "학습 중단 중..."

            for button in self.buttons:
                if button.text == "학습 중단":
                    button.text = "중단 중..."
    
    def return_to_menu(self):
        """
        메인 메뉴로 돌아가기
        """
        if self.is_training:
            self._stop_training()
        if self.return_callback:
            self.return_callback()
    
    def update(self, events):
        """
        학습 화면 상태 업데이트
        
        Args:
            events (list): pygame 이벤트 리스트
        """
        for event in events:
            if event.type == pygame.USEREVENT and hasattr(event, 'dict') and event.dict.get('training_finished', False):
                self._create_buttons()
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
    
    def draw(self):
        """
        학습 화면 그리기
        """
        self.display.fill(BACKGROUND_COLOR)

        title = "AI 학습 메뉴"
        title_text = self.title_font.render(title, True, BLACK)
        title_rect = title_text.get_rect(center=(WINDOW_WIDTH // 2, 50))
        self.display.blit(title_text, title_rect)

        info_y = 100
        line_height = 25

        mode_text = "이어서 학습" if self.continue_training else "새로운 학습"
        mode_surf = self.font.render(f"모드: {mode_text}", True, BLACK)
        mode_rect = mode_surf.get_rect(center=(WINDOW_WIDTH // 2, info_y))
        self.display.blit(mode_surf, mode_rect)

        stat_texts = [
            f"총 학습 게임 수: {self.stats['games_played']}",
            f"흑돌 승리: {self.stats['black_wins']} ({self._get_percentage(self.stats['black_wins'], self.stats['games_played'])}%)",
            f"백돌 승리: {self.stats['white_wins']} ({self._get_percentage(self.stats['white_wins'], self.stats['games_played'])}%)",
            f"무승부: {self.stats['draws']} ({self._get_percentage(self.stats['draws'], self.stats['games_played'])}%)",
            f"평균 착수 횟수: {self.stats['avg_moves']:.1f}"
        ]
        
        for i, text in enumerate(stat_texts):
            y_pos = info_y + line_height * (i + 1)
            text_surf = self.font.render(text, True, BLACK)
            text_rect = text_surf.get_rect(center=(WINDOW_WIDTH // 2, y_pos))
            self.display.blit(text_surf, text_rect)

        if self.is_training:
            progress_y = info_y + line_height * (len(stat_texts) + 2)

            progress_text = f"학습 진행: {self.current_episode} / {self.total_episodes} ({self._get_percentage(self.current_episode, self.total_episodes)}%)"
            prog_surf = self.font.render(progress_text, True, BLACK)
            prog_rect = prog_surf.get_rect(center=(WINDOW_WIDTH // 2, progress_y))
            self.display.blit(prog_surf, prog_rect)

            bar_width = 400
            bar_height = 20
            bar_x = (WINDOW_WIDTH - bar_width) // 2
            bar_y = progress_y + line_height

            pygame.draw.rect(self.display, WHITE, (bar_x, bar_y, bar_width, bar_height))
            pygame.draw.rect(self.display, BLACK, (bar_x, bar_y, bar_width, bar_height), 1)

            if self.total_episodes > 0:
                fill_width = int(bar_width * (self.current_episode / self.total_episodes))
                pygame.draw.rect(self.display, (0, 128, 0), (bar_x, bar_y, fill_width, bar_height))

            time_text = f"경과 시간: {self._format_time(self.elapsed_time)}"
            time_surf = self.font.render(time_text, True, BLACK)
            time_rect = time_surf.get_rect(center=(WINDOW_WIDTH // 2, bar_y + bar_height + line_height))
            self.display.blit(time_surf, time_rect)

            if self.current_episode > 0 and self.elapsed_time > 0:
                time_per_episode = self.elapsed_time / self.current_episode
                remaining_episodes = self.total_episodes - self.current_episode
                remaining_time = time_per_episode * remaining_episodes
                
                est_text = f"예상 완료: {self._format_time(remaining_time)} 남음"
                est_surf = self.font.render(est_text, True, BLACK)
                est_rect = est_surf.get_rect(center=(WINDOW_WIDTH // 2, bar_y + bar_height + line_height * 2))
                self.display.blit(est_surf, est_rect)
        else:
            guide_y = info_y + line_height * (len(stat_texts) + 2)
            guide_text = "AI 학습을 시작하려면 아래 버튼 중 하나를 선택하세요."
            guide_surf = self.font.render(guide_text, True, BLACK)
            guide_rect = guide_surf.get_rect(center=(WINDOW_WIDTH // 2, guide_y))
            self.display.blit(guide_surf, guide_rect)
            
            tip_y = guide_y + line_height * 1.5
            tip_text = "학습 횟수가 많을수록 AI의 실력이 향상되지만, 학습 시간이 오래 걸립니다."
            tip_surf = self.small_font.render(tip_text, True, BLACK)
            tip_rect = tip_surf.get_rect(center=(WINDOW_WIDTH // 2, tip_y))
            self.display.blit(tip_surf, tip_rect)

        for button in self.buttons:
            button.draw(self.display)
    
    def _get_percentage(self, part, total):
        """
        백분율 계산
        
        Args:
            part (int): 부분값
            total (int): 전체값
            
        Returns:
            float: 백분율
        """
        if total == 0:
            return 0
        return round(part / total * 100, 1)
    
    def _format_time(self, seconds):
        """
        시간 포맷 변환
        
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