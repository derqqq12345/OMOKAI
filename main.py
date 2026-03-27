#!/usr/bin/env python
# -*- coding: utf-8 -*-

"""
오목마스터(Omok Master) 메인
"""

import os
import sys
import pygame
from ui.menu import Menu
from utils.constants import WINDOW_WIDTH, WINDOW_HEIGHT, FPS, TITLE

def main():
    """
    게임의 메인 실행 함수
    """
    os.makedirs("data", exist_ok=True)

    pygame.init()
    display = pygame.display.set_mode((WINDOW_WIDTH, WINDOW_HEIGHT))
    pygame.display.set_caption(TITLE)
    clock = pygame.time.Clock()

    menu = Menu(display)

    running = True
    frame_count = 0
    
    while running:
        events = pygame.event.get()
        for event in events:
            if event.type == pygame.QUIT:
                running = False

        menu.update(events)
        menu.draw()

        pygame.display.flip()

        frame_count += 1
        if frame_count % 100 == 0:
            # print(f"Current FPS: {int(clock.get_fps())}")
            frame_count = 0

        clock.tick(FPS)

    pygame.quit()
    sys.exit()

if __name__ == "__main__":
    main()