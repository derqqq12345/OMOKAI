"""
오목 게임에서 사용하는 상수와 설정값
"""

# 윈도우 설정
WINDOW_WIDTH = 800
WINDOW_HEIGHT = 600
TITLE = "오목마스터 (Omok Master)"
FPS = 60

# 색상
BLACK = (0, 0, 0)
WHITE = (255, 255, 255)
GRAY = (200, 200, 200)
RED = (255, 0, 0)
BLUE = (0, 0, 255)
BROWN = (165, 42, 42)
LIGHT_BROWN = (222, 184, 135)
DARK_BROWN = (101, 67, 33)
YELLOW = (255, 255, 0)
GREEN = (0, 128, 0)
BACKGROUND_COLOR = LIGHT_BROWN

# 오목판 설정
BOARD_SIZE = 15  # 15x15 바둑판
CELL_SIZE = 30   # 각 셀의 픽셀 크기
STONE_RADIUS = 12  # 돌 반지름
BOARD_PADDING = 30  # 테두리 여백

# 게임 설정
EMPTY = 0
BLACK_STONE = 1
WHITE_STONE = 2

# 메뉴 설정
BUTTON_WIDTH = 200
BUTTON_HEIGHT = 50
BUTTON_PADDING = 20

# AI 설정
AI_THINKING_TIME = 1.0  # AI 사고 시간 (초)
MAX_DEPTH = 2  # 초기 AI 탐색 깊이

# 파일 경로
AI_DATA_PATH = "data/ai_model.json"
GAME_SETTINGS_PATH = "data/settings.json"

# 학습 설정
LEARNING_RATE = 0.01
DISCOUNT_FACTOR = 0.95
EXPLORATION_RATE = 0.3
BATCH_SIZE = 64 