# main.py — Entry point + Main Menu
# Run this file to start the game:  py -3.11 main.py

import pygame
import sys
import cv2

import settings_manager as sm
from constants import WHITE, RED, BLUE, CYAN, FPS
from screens   import settings_menu
from game      import run_game


def main_menu():
    pygame.mouse.set_visible(True)
    pygame.event.set_grab(True)
    pygame.mixer.music.load("mainmusic.mp3")
    pygame.mixer.music.play(-1)

    while True:
        # Rebuild every frame so resolution changes take immediate effect
        menu_font     = pygame.font.SysFont("Arial", int(22 * sm.SCALE_Y), bold=True)
        menu_big_font = pygame.font.SysFont("Arial", int(52 * sm.SCALE_Y), bold=True)

        btn_w = int(200 * sm.SCALE_X)
        btn_h = int(52  * sm.SCALE_Y)
        cx    = sm.WIDTH  // 2
        cy    = sm.HEIGHT // 2

        level_buttons = [
            pygame.Rect(cx - int(220 * sm.SCALE_X), cy - int(80 * sm.SCALE_Y), int(120 * sm.SCALE_X), btn_h),
            pygame.Rect(cx - int(60  * sm.SCALE_X), cy - int(80 * sm.SCALE_Y), int(120 * sm.SCALE_X), btn_h),
            pygame.Rect(cx + int(100 * sm.SCALE_X), cy - int(80 * sm.SCALE_Y), int(120 * sm.SCALE_X), btn_h),
        ]
        settings_btn = pygame.Rect(cx - btn_w // 2, cy,                     btn_w, btn_h)
        quit_btn     = pygame.Rect(cx - btn_w // 2, cy + int(80 * sm.SCALE_Y), btn_w, btn_h)

        # ── Draw background video / fallback ─────────────────────────
        if sm.video is not None:
            ret, frame = sm.video.read()
            if not ret or frame is None:
                sm.video.set(cv2.CAP_PROP_POS_FRAMES, 0)
                sm.screen.blit(sm.background_img, (0, 0))
            else:
                try:
                    frame = cv2.resize(frame, (sm.WIDTH, sm.HEIGHT))
                    frame = cv2.cvtColor(frame, cv2.COLOR_BGR2RGB)
                    sm.screen.blit(
                        pygame.image.frombuffer(frame.tobytes(), frame.shape[1::-1], "RGB"),
                        (0, 0)
                    )
                except Exception as e:
                    print(f"Video frame error: {e}")
                    sm.screen.blit(sm.background_img, (0, 0))
        else:
            sm.screen.blit(sm.background_img, (0, 0))

        # ── Title ────────────────────────────────────────────────────
        title = menu_big_font.render("Brick Breaker", True, CYAN)
        sm.screen.blit(title, title.get_rect(center=(cx, sm.HEIGHT // 6)))

        # ── Buttons ──────────────────────────────────────────────────
        mx, my = pygame.mouse.get_pos()
        btn_data = [
            (level_buttons[0], (0, 200, 0),   (0, 160, 0),   "Level 1"),
            (level_buttons[1], (128, 0, 128), (100, 0, 100), "Level 2"),
            (level_buttons[2], RED,           (200, 0, 0),   "Level 3"),
            (settings_btn,     BLUE,          (0, 0, 200),   "Settings"),
            (quit_btn,         RED,           (200, 0, 0),   "Quit"),
        ]
        for btn, col, hov_col, label in btn_data:
            c = hov_col if btn.collidepoint(mx, my) else col
            pygame.draw.rect(sm.screen, c, btn, border_radius=10)
            txt = menu_font.render(label, True, WHITE)
            sm.screen.blit(txt, txt.get_rect(center=btn.center))

        # ── Events ───────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                for i, lb in enumerate(level_buttons):
                    if lb.collidepoint(mx, my):
                        pygame.mixer.music.stop()
                        run_game(level=i + 1)
                        pygame.mixer.music.load("mainmusic.mp3")
                        pygame.mixer.music.play(-1)
                if settings_btn.collidepoint(mx, my):
                    settings_menu()
                elif quit_btn.collidepoint(mx, my):
                    return False

        pygame.display.flip()
        sm.clock.tick(FPS)


if __name__ == "__main__":
    while main_menu() is not False:
        pass
    pygame.quit()
    sys.exit()
