# screens.py — Win, Game Over, Settings, and Pause menu screens

import pygame
import sys
import math

import settings_manager as sm
from constants import (
    WHITE, BLACK, RED, GREEN, BLUE, CYAN, ORANGE,
    FPS, RESOLUTIONS
)


# ══════════════════════════════════════════════════════════════════════
#  WIN SCREEN
# ══════════════════════════════════════════════════════════════════════
def win_screen(level):
    pygame.mouse.set_visible(True)
    pygame.event.set_grab(False)

    try:
        background = pygame.image.load("youwin.jpg")
        background = pygame.transform.scale(background, (sm.WIDTH, sm.HEIGHT))
    except Exception:
        background = pygame.Surface((sm.WIDTH, sm.HEIGHT))
        background.fill((10, 10, 30))

    popup_surface = pygame.Surface(
        (int(400 * sm.SCALE_X), int(200 * sm.SCALE_Y)), pygame.SRCALPHA
    )
    popup_rect  = popup_surface.get_rect(center=(sm.WIDTH // 2, sm.HEIGHT // 2))
    restart_btn = pygame.Rect(
        popup_rect.left  + int(50  * sm.SCALE_X),
        popup_rect.bottom - int(70 * sm.SCALE_Y),
        int(120 * sm.SCALE_X), int(40 * sm.SCALE_Y)
    )
    quit_btn = pygame.Rect(
        popup_rect.right - int(170 * sm.SCALE_X),
        popup_rect.bottom - int(70 * sm.SCALE_Y),
        int(120 * sm.SCALE_X), int(40 * sm.SCALE_Y)
    )

    while True:
        mx, my = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if restart_btn.collidepoint(event.pos):
                    return True
                elif quit_btn.collidepoint(event.pos):
                    return False

        sm.screen.blit(background, (0, 0))
        popup_surface.fill((30, 30, 30, 200))
        sm.screen.blit(popup_surface, popup_rect)

        hover_r = restart_btn.collidepoint((mx, my))
        hover_q = quit_btn.collidepoint((mx, my))
        rd = restart_btn.inflate(10, 10) if hover_r else restart_btn
        qd = quit_btn.inflate(10, 10)   if hover_q else quit_btn

        pygame.draw.rect(sm.screen, (0, 200, 0) if hover_r else GREEN, rd, border_radius=12)
        pygame.draw.rect(sm.screen, (200, 0, 0) if hover_q else RED,   qd, border_radius=12)

        rt = sm.font.render("Restart", True, WHITE)
        qt = sm.font.render("Quit",    True, WHITE)
        sm.screen.blit(rt, rd.move((rd.width - rt.get_width()) // 2 - 10, 5))
        sm.screen.blit(qt, qd.move((qd.width - qt.get_width()) // 2 - 5,  5))

        title = sm.big_font.render("You Win!", True, CYAN)
        sm.screen.blit(title, title.get_rect(center=(sm.WIDTH // 2, sm.HEIGHT // 2 - 80)))

        pygame.mouse.set_visible(True)
        pygame.display.flip()
        sm.clock.tick(FPS)


# ══════════════════════════════════════════════════════════════════════
#  GAME OVER SCREEN
# ══════════════════════════════════════════════════════════════════════
def game_over_screen():
    pygame.mouse.set_visible(True)
    pygame.event.set_grab(False)

    try:
        background = pygame.image.load("lost.png")
        background = pygame.transform.scale(background, (sm.WIDTH, sm.HEIGHT))
    except Exception:
        background = pygame.Surface((sm.WIDTH, sm.HEIGHT))
        background.fill((10, 10, 30))

    popup_surface = pygame.Surface(
        (int(400 * sm.SCALE_X), int(200 * sm.SCALE_Y)), pygame.SRCALPHA
    )
    popup_rect  = popup_surface.get_rect(center=(sm.WIDTH // 2, sm.HEIGHT // 2))
    restart_btn = pygame.Rect(
        popup_rect.left  + int(50  * sm.SCALE_X),
        popup_rect.bottom - int(70 * sm.SCALE_Y),
        int(120 * sm.SCALE_X), int(40 * sm.SCALE_Y)
    )
    quit_btn = pygame.Rect(
        popup_rect.right - int(170 * sm.SCALE_X),
        popup_rect.bottom - int(70 * sm.SCALE_Y),
        int(120 * sm.SCALE_X), int(40 * sm.SCALE_Y)
    )

    while True:
        mx, my = pygame.mouse.get_pos()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if restart_btn.collidepoint(event.pos):
                    return True
                elif quit_btn.collidepoint(event.pos):
                    return False

        sm.screen.blit(background, (0, 0))
        popup_surface.fill((30, 30, 30, 200))
        sm.screen.blit(popup_surface, popup_rect)

        hover_r = restart_btn.collidepoint((mx, my))
        hover_q = quit_btn.collidepoint((mx, my))
        rd = restart_btn.inflate(10, 10) if hover_r else restart_btn
        qd = quit_btn.inflate(10, 10)   if hover_q else quit_btn

        pygame.draw.rect(sm.screen, (0, 200, 0) if hover_r else GREEN, rd, border_radius=12)
        pygame.draw.rect(sm.screen, (200, 0, 0) if hover_q else RED,   qd, border_radius=12)

        rt = sm.font.render("Restart", True, WHITE)
        qt = sm.font.render("Quit",    True, WHITE)
        sm.screen.blit(rt, rd.move((rd.width - rt.get_width()) // 2 - 10, 5))
        sm.screen.blit(qt, qd.move((qd.width - qt.get_width()) // 2 - 5,  5))

        title = sm.big_font.render("Game Over", True, CYAN)
        sm.screen.blit(title, title.get_rect(center=(sm.WIDTH // 2, sm.HEIGHT // 2 - 80)))

        pygame.display.flip()
        sm.clock.tick(FPS)


# ══════════════════════════════════════════════════════════════════════
#  SHARED UI HELPERS  (used by both Settings and Pause)
# ══════════════════════════════════════════════════════════════════════
def _draw_toggle(screen, s_font, label, value, rect):
    col = (50, 180, 80) if value else (100, 100, 100)
    pygame.draw.rect(screen, col, rect, border_radius=rect.height // 2)
    knob_x = rect.right - rect.height + 2 if value else rect.left + 2
    knob_r = pygame.Rect(knob_x, rect.y + 2, rect.height - 4, rect.height - 4)
    pygame.draw.ellipse(screen, WHITE, knob_r)
    lbl = s_font.render(label, True, WHITE)
    screen.blit(lbl, (rect.x - lbl.get_width() - int(20 * sm.SCALE_X),
                      rect.y + (rect.height - lbl.get_height()) // 2))


def _draw_slider(screen, s_font, label, value, rect):
    pygame.draw.rect(screen, (60, 60, 80), rect, border_radius=6)
    fill = pygame.Rect(rect.x, rect.y, int(rect.width * value), rect.height)
    pygame.draw.rect(screen, (50, 160, 220), fill, border_radius=6)
    knob_x = rect.x + int(rect.width * value)
    knob_r = pygame.Rect(
        knob_x - int(10 * sm.SCALE_X), rect.y - int(6 * sm.SCALE_Y),
        int(20 * sm.SCALE_X), rect.height + int(12 * sm.SCALE_Y)
    )
    pygame.draw.ellipse(screen, WHITE, knob_r)
    lbl = s_font.render(label, True, WHITE)
    screen.blit(lbl, (rect.x, rect.y - int(28 * sm.SCALE_Y)))
    pct = s_font.render(f"{int(value * 100)}%", True, (180, 180, 180))
    screen.blit(pct, (rect.right - pct.get_width(), rect.y - int(28 * sm.SCALE_Y)))


def _glass_button(screen, rect, col, hover, label, font):
    """Draw a frosted-glass style button."""
    db = rect.inflate(10, 6) if hover else rect
    bs = pygame.Surface((db.width, db.height), pygame.SRCALPHA)
    bs.fill((col[0], col[1], col[2], 210))
    shine = pygame.Surface((db.width, db.height // 2), pygame.SRCALPHA)
    shine.fill((255, 255, 255, 35))
    bs.blit(shine, (0, 0))
    screen.blit(bs, db)
    bdr = pygame.Surface((db.width, db.height), pygame.SRCALPHA)
    pygame.draw.rect(bdr, (255, 255, 255, 100 if hover else 35),
                     (0, 0, db.width, db.height), 2, border_radius=12)
    screen.blit(bdr, db)
    lbl = font.render(label, True, WHITE)
    screen.blit(lbl, lbl.get_rect(center=db.center))
    return db  # return actual drawn rect for click detection


# ══════════════════════════════════════════════════════════════════════
#  SETTINGS MENU
# ══════════════════════════════════════════════════════════════════════
def settings_menu():
    pygame.mouse.set_visible(True)
    pygame.event.set_grab(True)

    try:
        background = pygame.image.load("settingbackground.jpg")
        background = pygame.transform.scale(background, (sm.WIDTH, sm.HEIGHT))
    except Exception:
        background = pygame.Surface((sm.WIDTH, sm.HEIGHT))
        background.fill((10, 10, 30))

    active_tab   = 0
    tab_labels   = ["VIDEO", "AUDIO", "CONTROLS"]
    dragging_vol = False

    while True:
        # Live mute-on-unfocus
        if sm.mute_on_unfocus and not pygame.key.get_focused():
            pygame.mixer.music.set_volume(0)
        else:
            pygame.mixer.music.set_volume(sm.master_volume)

        mx, my = pygame.mouse.get_pos()

        s_font = pygame.font.SysFont("Arial", int(20 * sm.SCALE_Y), bold=False)
        h_font = pygame.font.SysFont("Arial", int(17 * sm.SCALE_Y), bold=True)
        t_font = pygame.font.SysFont("Arial", int(48 * sm.SCALE_Y), bold=True)

        sm.screen.blit(background, (0, 0))
        overlay = pygame.Surface((sm.WIDTH, sm.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 20, 160))
        sm.screen.blit(overlay, (0, 0))

        # Title
        title = t_font.render("SETTINGS", True, CYAN)
        sm.screen.blit(title, title.get_rect(center=(sm.WIDTH // 2, int(55 * sm.SCALE_Y))))

        # ── Tabs ─────────────────────────────────────────────────────
        tab_w = int(160 * sm.SCALE_X)
        tab_h = int(40  * sm.SCALE_Y)
        tab_y = int(100 * sm.SCALE_Y)
        total_w = len(tab_labels) * tab_w + (len(tab_labels) - 1) * int(8 * sm.SCALE_X)
        tab_sx  = sm.WIDTH // 2 - total_w // 2
        tab_rects = []
        for i, label in enumerate(tab_labels):
            tr = pygame.Rect(tab_sx + i * (tab_w + int(8 * sm.SCALE_X)), tab_y, tab_w, tab_h)
            tab_rects.append(tr)
            col = (50, 160, 220) if i == active_tab else (40, 40, 60)
            pygame.draw.rect(sm.screen, col, tr, border_radius=8)
            if i == active_tab:
                pygame.draw.rect(sm.screen, CYAN, tr, 2, border_radius=8)
            tl = h_font.render(label, True, WHITE)
            sm.screen.blit(tl, tl.get_rect(center=tr.center))

        # ── Panel ────────────────────────────────────────────────────
        panel_rect = pygame.Rect(
            int(80 * sm.SCALE_X), int(155 * sm.SCALE_Y),
            sm.WIDTH - int(160 * sm.SCALE_X), int(360 * sm.SCALE_Y)
        )
        ps = pygame.Surface((panel_rect.width, panel_rect.height), pygame.SRCALPHA)
        ps.fill((255, 255, 255, 15))
        pygame.draw.rect(ps, (100, 180, 255, 60),
                         (0, 0, panel_rect.width, panel_rect.height), 2, border_radius=16)
        sm.screen.blit(ps, panel_rect)

        px  = panel_rect.x + int(40 * sm.SCALE_X)
        py  = panel_rect.y + int(30 * sm.SCALE_Y)
        row = int(60 * sm.SCALE_Y)

        # Pre-build all interactive rects (always present so events work on every tab)
        res_btn_w = int(130 * sm.SCALE_X)
        res_btn_h = int(34  * sm.SCALE_Y)
        res_gap   = int(12  * sm.SCALE_X)
        res_btns  = [
            pygame.Rect(px + i * (res_btn_w + res_gap), py + int(32 * sm.SCALE_Y),
                        res_btn_w, res_btn_h)
            for i in range(len(RESOLUTIONS))
        ]
        fs_toggle_rect = pygame.Rect(px + int(220 * sm.SCALE_X), py + row + int(30 * sm.SCALE_Y),  int(52 * sm.SCALE_X), int(26 * sm.SCALE_Y))
        mb_toggle_rect = pygame.Rect(px + int(220 * sm.SCALE_X), py + row * 2 + int(20 * sm.SCALE_Y), int(52 * sm.SCALE_X), int(26 * sm.SCALE_Y))
        vs_toggle_rect = pygame.Rect(px + int(220 * sm.SCALE_X), py + row * 3 + int(10 * sm.SCALE_Y), int(52 * sm.SCALE_X), int(26 * sm.SCALE_Y))
        vol_slider     = pygame.Rect(px, py + int(40 * sm.SCALE_Y), int(500 * sm.SCALE_X), int(12 * sm.SCALE_Y))
        muf_rect       = pygame.Rect(px + int(220 * sm.SCALE_X), py + row + int(40 * sm.SCALE_Y), int(52 * sm.SCALE_X), int(26 * sm.SCALE_Y))
        hand_ctrl_rect = pygame.Rect(px + int(220 * sm.SCALE_X), py + int(160 * sm.SCALE_Y),      int(52 * sm.SCALE_X), int(26 * sm.SCALE_Y))

        # ── VIDEO tab ────────────────────────────────────────────────
        if active_tab == 0:
            sm.screen.blit(h_font.render("RESOLUTION", True, (150, 200, 255)), (px, py))
            for i, res in enumerate(RESOLUTIONS):
                rb  = res_btns[i]
                sel = (i == sm.current_resolution_index)
                pygame.draw.rect(sm.screen, (50, 160, 220) if sel else (40, 40, 65), rb, border_radius=8)
                if sel:
                    pygame.draw.rect(sm.screen, CYAN, rb, 2, border_radius=8)
                rl = s_font.render(f"{res[0]}x{res[1]}", True, WHITE)
                sm.screen.blit(rl, rl.get_rect(center=rb.center))
            _draw_toggle(sm.screen, s_font, "FULLSCREEN",  sm.fullscreen,           fs_toggle_rect)
            _draw_toggle(sm.screen, s_font, "MOTION BLUR", sm.motion_blur_enabled,  mb_toggle_rect)
            _draw_toggle(sm.screen, s_font, "VSYNC",       sm.vsync,                vs_toggle_rect)

        # ── AUDIO tab ────────────────────────────────────────────────
        elif active_tab == 1:
            sm.screen.blit(h_font.render("MASTER VOLUME", True, (150, 200, 255)), (px, py))
            _draw_slider(sm.screen, s_font, "", sm.master_volume, vol_slider)
            _draw_toggle(sm.screen, s_font, "MUTE WHEN UNFOCUSED", sm.mute_on_unfocus, muf_rect)
            info = s_font.render("Mutes game audio when you switch to another window.", True, (120, 120, 140))
            sm.screen.blit(info, (px, py + row + int(80 * sm.SCALE_Y)))

        # ── CONTROLS tab ─────────────────────────────────────────────
        elif active_tab == 2:
            sm.screen.blit(h_font.render("KEY BINDINGS", True, (150, 200, 255)), (px, py))
            for i, (label, key, tag) in enumerate(
                [("MOVE LEFT", sm.left_key, "left"), ("MOVE RIGHT", sm.right_key, "right")]
            ):
                ky = py + int(40 * sm.SCALE_Y) + i * int(55 * sm.SCALE_Y)
                sm.screen.blit(s_font.render(label, True, WHITE), (px, ky))
                kb_rect = pygame.Rect(px + int(200 * sm.SCALE_X), ky - int(4 * sm.SCALE_Y),
                                      int(140 * sm.SCALE_X), int(34 * sm.SCALE_Y))
                is_reb = sm.rebinding == tag
                pygame.draw.rect(sm.screen, (200, 140, 20) if is_reb else (40, 40, 65), kb_rect, border_radius=8)
                pygame.draw.rect(sm.screen, ORANGE if is_reb else (80, 80, 100), kb_rect, 2, border_radius=8)
                kl = s_font.render("PRESS KEY..." if is_reb else pygame.key.name(key).upper(), True, WHITE)
                sm.screen.blit(kl, kl.get_rect(center=kb_rect.center))

            # Hand gesture toggle
            _draw_toggle(sm.screen, s_font, "HAND GESTURE CONTROL", sm.hand_control, hand_ctrl_rect)
            from hand_tracker import MEDIAPIPE_AVAILABLE
            if not MEDIAPIPE_AVAILABLE:
                warn = s_font.render("  mediapipe not installed — run: pip install mediapipe", True, (255, 80, 80))
                sm.screen.blit(warn, (px, hand_ctrl_rect.y + int(32 * sm.SCALE_Y)))

        # ── Back button ──────────────────────────────────────────────
        back_rect  = pygame.Rect(sm.WIDTH // 2 - int(80 * sm.SCALE_X),
                                 panel_rect.bottom + int(18 * sm.SCALE_Y),
                                 int(160 * sm.SCALE_X), int(42 * sm.SCALE_Y))
        back_hover = back_rect.collidepoint(mx, my)
        pygame.draw.rect(sm.screen, (80, 80, 120) if back_hover else (60, 60, 90), back_rect, border_radius=10)
        pygame.draw.rect(sm.screen, (120, 120, 180), back_rect, 2, border_radius=10)
        bl = h_font.render("BACK", True, WHITE)
        sm.screen.blit(bl, bl.get_rect(center=back_rect.center))

        pygame.display.flip()

        # ── Events ───────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()

            elif event.type == pygame.KEYDOWN:
                if sm.rebinding == "left":
                    sm.left_key  = event.key;  sm.rebinding = None
                elif sm.rebinding == "right":
                    sm.right_key = event.key;  sm.rebinding = None
                elif event.key == pygame.K_ESCAPE:
                    return

            elif event.type == pygame.MOUSEBUTTONDOWN:
                for i, tr in enumerate(tab_rects):
                    if tr.collidepoint(mx, my):
                        active_tab = i

                if active_tab == 0:
                    for i, rb in enumerate(res_btns):
                        if rb.collidepoint(mx, my):
                            sm.current_resolution_index = i
                            sm.update_resolution(i, sm.fullscreen)
                            try:
                                background = pygame.image.load("settingbackground.jpg")
                                background = pygame.transform.scale(background, (sm.WIDTH, sm.HEIGHT))
                            except Exception:
                                background = pygame.Surface((sm.WIDTH, sm.HEIGHT))
                                background.fill((10, 10, 30))
                    if fs_toggle_rect.collidepoint(mx, my):
                        sm.fullscreen = not sm.fullscreen
                        sm.update_resolution(sm.current_resolution_index, sm.fullscreen)
                        try:
                            background = pygame.image.load("settingbackground.jpg")
                            background = pygame.transform.scale(background, (sm.WIDTH, sm.HEIGHT))
                        except Exception:
                            background = pygame.Surface((sm.WIDTH, sm.HEIGHT))
                            background.fill((10, 10, 30))
                    elif mb_toggle_rect.collidepoint(mx, my):
                        sm.motion_blur_enabled = not sm.motion_blur_enabled
                    elif vs_toggle_rect.collidepoint(mx, my):
                        sm.vsync = not sm.vsync
                        sm.settings["vsync"] = sm.vsync
                        sm.save_settings(sm.settings)

                elif active_tab == 1:
                    if vol_slider.collidepoint(mx, my):
                        dragging_vol  = True
                        sm.master_volume = max(0.0, min(1.0, (mx - vol_slider.x) / vol_slider.width))
                        pygame.mixer.music.set_volume(sm.master_volume)
                        sm.settings["master_volume"] = sm.master_volume
                        sm.save_settings(sm.settings)
                    if muf_rect.collidepoint(mx, my):
                        sm.mute_on_unfocus = not sm.mute_on_unfocus
                        sm.settings["mute_on_unfocus"] = sm.mute_on_unfocus
                        sm.save_settings(sm.settings)

                elif active_tab == 2:
                    for i, (label, key, tag) in enumerate(
                        [("MOVE LEFT", sm.left_key, "left"), ("MOVE RIGHT", sm.right_key, "right")]
                    ):
                        ky = py + int(40 * sm.SCALE_Y) + i * int(55 * sm.SCALE_Y)
                        kb_rect = pygame.Rect(px + int(200 * sm.SCALE_X), ky - int(4 * sm.SCALE_Y),
                                              int(140 * sm.SCALE_X), int(34 * sm.SCALE_Y))
                        if kb_rect.collidepoint(mx, my):
                            sm.rebinding = tag
                    if hand_ctrl_rect.collidepoint(mx, my):
                        sm.hand_control = not sm.hand_control
                        sm.settings["hand_control"] = sm.hand_control
                        sm.save_settings(sm.settings)

                if back_rect.collidepoint(mx, my):
                    return

            elif event.type == pygame.MOUSEBUTTONUP:
                dragging_vol = False

            elif event.type == pygame.MOUSEMOTION:
                if dragging_vol and active_tab == 1:
                    sm.master_volume = max(0.0, min(1.0, (mx - vol_slider.x) / vol_slider.width))
                    pygame.mixer.music.set_volume(sm.master_volume)
                    sm.settings["master_volume"] = sm.master_volume
                    sm.save_settings(sm.settings)

        sm.clock.tick(FPS)


# ══════════════════════════════════════════════════════════════════════
#  PAUSE MENU  (called from game.py, returns "resume"|"restart"|"quit")
# ══════════════════════════════════════════════════════════════════════
def pause_menu():
    """Runs the pause overlay. Returns 'resume', 'restart', or 'quit'."""
    pygame.mouse.set_visible(True)
    pygame.event.set_grab(False)

    cx = sm.WIDTH  // 2
    cy = sm.HEIGHT // 2

    btn_w   = int(320 * sm.SCALE_X)
    btn_h   = int(52  * sm.SCALE_Y)
    btn_gap = int(16  * sm.SCALE_Y)
    panel_w = int(460 * sm.SCALE_X)
    panel_h = int(500 * sm.SCALE_Y)

    total_btns_h = 4 * btn_h + 3 * btn_gap
    first_btn_y  = cy - total_btns_h // 2 + int(40 * sm.SCALE_Y)

    resume_btn   = pygame.Rect(cx - btn_w // 2, first_btn_y,                          btn_w, btn_h)
    restart_btn  = pygame.Rect(cx - btn_w // 2, first_btn_y + (btn_h + btn_gap),      btn_w, btn_h)
    settings_btn = pygame.Rect(cx - btn_w // 2, first_btn_y + (btn_h + btn_gap) * 2,  btn_w, btn_h)
    quit_btn     = pygame.Rect(cx - btn_w // 2, first_btn_y + (btn_h + btn_gap) * 3,  btn_w, btn_h)

    panel_anim_y = -int(500 * sm.SCALE_Y)
    anim_speed   = int(35  * sm.SCALE_Y)
    pulse_t      = 0.0

    p_font = pygame.font.SysFont("Arial", int(20 * sm.SCALE_Y), bold=True)
    t_font = pygame.font.SysFont("Arial", int(48 * sm.SCALE_Y), bold=True)
    h_font = pygame.font.SysFont("Arial", int(16 * sm.SCALE_Y), bold=False)

    while True:
        pulse_t += 0.04
        if panel_anim_y < 0:
            panel_anim_y = min(panel_anim_y + anim_speed, 0)

        # Mute on unfocus while paused too
        if sm.mute_on_unfocus and not pygame.key.get_focused():
            pygame.mixer.music.set_volume(0)
        else:
            pygame.mixer.music.set_volume(sm.master_volume)

        # Dark overlay
        overlay = pygame.Surface((sm.WIDTH, sm.HEIGHT), pygame.SRCALPHA)
        overlay.fill((0, 0, 20, 170))
        sm.screen.blit(overlay, (0, 0))

        # Glass panel
        ps = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        ps.fill((255, 255, 255, 15))
        pygame.draw.rect(ps, (255, 255, 255, 25), (0, 0, panel_w, panel_h // 3))
        panel_rect = ps.get_rect(center=(cx, cy + int(30 * sm.SCALE_Y) + panel_anim_y))
        sm.screen.blit(ps, panel_rect)

        # Animated cyan border
        glow_a  = int(80 + 80 * abs(math.sin(pulse_t)))
        border_s = pygame.Surface((panel_w, panel_h), pygame.SRCALPHA)
        pygame.draw.rect(border_s, (100, 180, 255, glow_a), (0, 0, panel_w, panel_h), 2, border_radius=16)
        sm.screen.blit(border_s, panel_rect)

        # Highlight strip
        hl = pygame.Surface((panel_w - 40, 2), pygame.SRCALPHA)
        hl.fill((255, 255, 255, 50))
        sm.screen.blit(hl, (panel_rect.x + 20, panel_rect.y + 16))

        # Title
        title_col  = (0, int(180 + 70 * abs(math.sin(pulse_t * 0.8))), 255)
        title_surf = t_font.render("PAUSED", True, title_col)
        sm.screen.blit(title_surf, title_surf.get_rect(center=(cx, panel_rect.y + int(45 * sm.SCALE_Y))))

        # Divider
        div_s = pygame.Surface((panel_w - int(60 * sm.SCALE_X), 1), pygame.SRCALPHA)
        div_s.fill((255, 255, 255, 40))
        sm.screen.blit(div_s, div_s.get_rect(center=(cx, panel_rect.y + int(80 * sm.SCALE_Y))))

        # Buttons
        pmx, pmy = pygame.mouse.get_pos()
        btn_info = [
            (resume_btn,   (35, 160, 80),  (50, 200, 100), "RESUME"),
            (restart_btn,  (30, 110, 180), (45, 140, 220), "RESTART"),
            (settings_btn, (80, 60, 160),  (110, 80, 200), "SETTINGS"),
            (quit_btn,     (170, 35, 45),  (210, 55, 65),  "QUIT TO MENU"),
        ]
        drawn_btns = {}
        for btn, base_col, hov_col, label in btn_info:
            ab    = btn.move(0, panel_anim_y)
            hover = ab.collidepoint(pmx, pmy)
            col   = hov_col if hover else base_col
            db    = _glass_button(sm.screen, ab, col, hover, label, p_font)
            drawn_btns[label] = (btn, panel_anim_y)

        # ESC hint
        hint = h_font.render("Press ESC to resume", True, (130, 130, 150))
        sm.screen.blit(hint, hint.get_rect(center=(cx, panel_rect.bottom - int(18 * sm.SCALE_Y))))

        pygame.display.flip()

        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.quit(); sys.exit()
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                pygame.mouse.set_visible(False)
                pygame.event.set_grab(True)
                return "resume"
            elif event.type == pygame.MOUSEBUTTONDOWN:
                if resume_btn.move(0, panel_anim_y).collidepoint(event.pos):
                    pygame.mouse.set_visible(False)
                    pygame.event.set_grab(True)
                    return "resume"
                elif restart_btn.move(0, panel_anim_y).collidepoint(event.pos):
                    return "restart"
                elif settings_btn.move(0, panel_anim_y).collidepoint(event.pos):
                    settings_menu()   # opens settings; returns here on Back
                elif quit_btn.move(0, panel_anim_y).collidepoint(event.pos):
                    return "quit"

        sm.clock.tick(FPS)
