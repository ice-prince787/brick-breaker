# game.py — Main game loop

import pygame
import sys
import time
import random

import settings_manager as sm
from constants      import WHITE, FPS
from sprites        import Paddle, Ball, Powerup, POWERUP_TYPES, create_bricks
from screens        import win_screen, game_over_screen, pause_menu
from hand_tracker   import HandTracker


def run_game(level=1):
    pygame.mouse.set_visible(False)
    pygame.event.set_grab(True)
    sm.screen.fill((0, 0, 0))
    pygame.display.flip()

    brick_hit_count    = 0
    lives              = 3
    from constants import LIVES
    lives = LIVES

    paddle      = Paddle()
    ball        = Ball()
    bricks      = create_bricks(level)
    ball.reset_on_paddle(paddle)
    powerups    = pygame.sprite.Group()   # falling powerup capsules
    extra_balls = pygame.sprite.Group()   # extra ball sprites (multi_ball)

    # Active powerup timers  {kind: expiry_time}  — None kinds are permanent (extra_life)
    active_powerups = {}
    POWERUP_DURATION = {
        "wide_paddle": 8.0,
        "slow_ball":   8.0,
        "extra_life":  None,   # instant, no timer
        "multi_ball":  10.0,
        "fireball":    6.0,
    }
    # Original ball speed stored so slow_ball can restore it
    base_ball_speed = (ball.vx ** 2 + ball.vy ** 2) ** 0.5
    fireball_active = False

    # Level background image — falls back to black if file missing
    try:
        _bg = pygame.image.load(f"level{level}back.png")
        level_bg = pygame.transform.scale(_bg, (sm.WIDTH, sm.HEIGHT))
    except Exception:
        level_bg = None

    # Persistent surface for motion blur — retains previous frames faded
    blur_surf = pygame.Surface((sm.WIDTH, sm.HEIGHT))
    if level_bg:
        blur_surf.blit(level_bg, (0, 0))
    else:
        blur_surf.fill((0, 0, 0))

    # ── Hand tracker ─────────────────────────────────────────────────
    tracker = HandTracker()
    if sm.hand_control:
        tracker.start()

    music_map = {1: "music.mp3", 2: "music2.mp3", 3: "music3.mp3"}
    pygame.mixer.music.load(music_map.get(level, "music.mp3"))
    pygame.mixer.music.play(-1)

    while True:
        dt = sm.clock.tick(FPS) / 1000.0  # seconds since last frame, capped sanely
        dt = min(dt, 0.05)  # cap at 50ms to avoid huge jumps if game freezes

        # Mute on unfocus
        if sm.mute_on_unfocus and not pygame.key.get_focused():
            pygame.mixer.music.set_volume(0)
        else:
            pygame.mixer.music.set_volume(sm.master_volume)

        # ── Events ───────────────────────────────────────────────────
        for event in pygame.event.get():
            if event.type == pygame.QUIT:
                pygame.mixer.music.stop()
                tracker.stop()
                pygame.mouse.set_visible(True)
                pygame.event.set_grab(False)
                return
            elif event.type == pygame.KEYDOWN and event.key == pygame.K_ESCAPE:
                # Open pause menu — it returns "resume", "restart", or "quit"
                _res_before = (sm.WIDTH, sm.HEIGHT)
                result = pause_menu()
                if result == "restart":
                    pygame.mixer.music.stop()
                    tracker.stop()
                    return run_game(level)
                elif result == "quit":
                    pygame.mixer.music.stop()
                    tracker.stop()
                    pygame.mouse.set_visible(True)
                    pygame.event.set_grab(False)
                    return
                # If resolution changed, rebuild blur_surf and rescale objects
                if (sm.WIDTH, sm.HEIGHT) != _res_before:
                    old_w, old_h = _res_before
                    sx = sm.WIDTH  / old_w
                    sy = sm.HEIGHT / old_h
                    blur_surf = pygame.Surface((sm.WIDTH, sm.HEIGHT))
                    blur_surf.fill((0, 0, 0))
                    # Rescale paddle
                    new_pw = int(paddle.rect.width  * sx)
                    new_ph = int(paddle.rect.height * sy)
                    paddle.resize(new_pw)
                    paddle.rect.centerx = int(paddle.rect.centerx * sx)
                    paddle.rect.centery = int(paddle.rect.centery * sy)
                    # Rescale ball
                    ball.fx  *= sx;  ball.fy  *= sy
                    ball.vx  *= sx;  ball.vy  *= sy
                    ball.rect.x = int(ball.fx)
                    ball.rect.y = int(ball.fy)
                    # Rescale bricks
                    for brick in bricks:
                        brick.rect.x = int(brick.rect.x * sx)
                        brick.rect.y = int(brick.rect.y * sy)
                        new_bw = int(brick.rect.width  * sx)
                        new_bh = int(brick.rect.height * sy)
                        brick.image = pygame.transform.scale(brick.image, (new_bw, new_bh))
                        brick.rect.width  = new_bw
                        brick.rect.height = new_bh
            elif event.type == pygame.MOUSEMOTION:
                if not sm.hand_control:
                    paddle.mouse_move(event.pos[0])
                    if not ball.active:
                        ball.reset_on_paddle(paddle)
            elif event.type == pygame.MOUSEBUTTONDOWN and event.button == 1:
                if not ball.active:
                    ball.active = True

        # ── Hand tracker paddle control ───────────────────────────────
        if sm.hand_control:
            pinch_x = tracker.get_pinch_x()
            if pinch_x is not None:
                # Map 0.0–1.0 to screen pixels
                target = int(pinch_x * sm.WIDTH)
                paddle.mouse_move(target)
                if not ball.active:
                    ball.reset_on_paddle(paddle)

        # ── Update ───────────────────────────────────────────────────
        paddle.update()
        ball.update(dt)
        bricks.update()   # for FadingBrick fade-in animation
        if not ball.active:
            ball.reset_on_paddle(paddle)
        powerups.update(dt)
        extra_balls.update(dt)

        # ── Paddle collision ─────────────────────────────────────────
        if ball.active and ball.rect.colliderect(paddle.rect):
            if ball.vy > 0:
                speed = (ball.vx ** 2 + ball.vy ** 2) ** 0.5
                rel   = (ball.rect.centerx - paddle.rect.centerx) / (paddle.rect.width / 2)
                rel   = max(-0.95, min(0.95, rel))
                ball.vx = speed * rel
                ball.vy = -abs(ball.vy)
                ball.fy = float(paddle.rect.top - ball.rect.height)
                ball.rect.bottom = paddle.rect.top

        # ── Brick collision ──────────────────────────────────────────
        if fireball_active:
            # Fireball: destroy bricks without bouncing
            hit_bricks = pygame.sprite.spritecollide(ball, bricks, True)
        else:
            hit_bricks = pygame.sprite.spritecollide(ball, bricks, True)
            if hit_bricks:
                ball.vy *= -1

        if hit_bricks:
            for brick in hit_bricks:
                # 20% chance to drop a powerup from any brick
                if random.random() < 0.03:
                    kind = random.choice(POWERUP_TYPES)
                    powerups.add(Powerup(brick.rect.centerx, brick.rect.centery, kind))

        # ── Powerup falling + collection ─────────────────────────────
        collected = pygame.sprite.spritecollide(paddle, powerups, True)
        for pu in collected:
            kind = pu.kind
            now  = time.time()

            if kind == "extra_life":
                lives += 1

            elif kind == "wide_paddle":
                active_powerups["wide_paddle"] = now + POWERUP_DURATION["wide_paddle"]
                paddle.resize(int(180 * sm.SCALE_X))

            elif kind == "slow_ball":
                active_powerups["slow_ball"] = now + POWERUP_DURATION["slow_ball"]
                spd = (ball.vx**2 + ball.vy**2) ** 0.5
                factor = 0.45
                ball.vx = ball.vx / spd * (spd * factor)
                ball.vy = ball.vy / spd * (spd * factor)
                for eb in extra_balls:
                    eb.vx = eb.vx / (abs(eb.vx) or 1) * abs(eb.vx) * factor
                    eb.vy = eb.vy / (abs(eb.vy) or 1) * abs(eb.vy) * factor

            elif kind == "multi_ball":
                active_powerups["multi_ball"] = now + POWERUP_DURATION["multi_ball"]
                for angle_offset in [-30, 30]:
                    import math
                    nb = Ball()
                    nb.rect.center = ball.rect.center
                    nb.fx = float(nb.rect.x)
                    nb.fy = float(nb.rect.y)
                    spd = (ball.vx**2 + ball.vy**2) ** 0.5
                    ang = math.atan2(ball.vy, ball.vx) + math.radians(angle_offset)
                    nb.vx = math.cos(ang) * spd
                    nb.vy = math.sin(ang) * spd
                    nb.active = True
                    extra_balls.add(nb)

            elif kind == "fireball":
                active_powerups["fireball"] = now + POWERUP_DURATION["fireball"]
                fireball_active = True
                # Tint ball orange
                size = ball.rect.width
                ball.image = pygame.Surface((size, size), pygame.SRCALPHA)
                pygame.draw.circle(ball.image, (255, 120, 30), (size//2, size//2), size//2)

        # ── Extra ball collisions ─────────────────────────────────────
        for eb in list(extra_balls):
            if eb.rect.bottom >= sm.HEIGHT:
                eb.kill()
                continue
            if eb.rect.colliderect(paddle.rect) and eb.vy > 0:
                spd = (eb.vx**2 + eb.vy**2) ** 0.5
                rel = (eb.rect.centerx - paddle.rect.centerx) / (paddle.rect.width / 2)
                rel = max(-0.95, min(0.95, rel))
                eb.vx = spd * rel
                eb.vy = -abs(eb.vy)
            if fireball_active:
                pygame.sprite.spritecollide(eb, bricks, True)
            else:
                hit = pygame.sprite.spritecollide(eb, bricks, True)
                if hit:
                    eb.vy *= -1

        # ── Powerup expiry ───────────────────────────────────────────
        now = time.time()
        expired = [k for k, t in active_powerups.items() if t is not None and now > t]
        for k in expired:
            del active_powerups[k]
            if k == "wide_paddle":
                paddle.resize(int(100 * sm.SCALE_X))
            elif k == "slow_ball":
                # Restore speed
                spd = (ball.vx**2 + ball.vy**2) ** 0.5
                if spd > 0:
                    ball.vx = ball.vx / spd * base_ball_speed
                    ball.vy = ball.vy / spd * base_ball_speed
            elif k == "multi_ball":
                extra_balls.empty()
            elif k == "fireball":
                fireball_active = False
                # Restore white ball
                size = ball.rect.width
                ball.image = pygame.Surface((size, size), pygame.SRCALPHA)
                pygame.draw.circle(ball.image, (255, 255, 255), (size//2, size//2), size//2)

        # ── Ball lost ────────────────────────────────────────────────
        if ball.rect.bottom >= sm.HEIGHT:
            lives -= 1
            if lives <= 0:
                pygame.mixer.music.stop()
                tracker.stop()
                pygame.mouse.set_visible(True)
                pygame.event.set_grab(False)
                if game_over_screen():
                    return run_game(level)
                return
            ball.active = False
            ball.reset_on_paddle(paddle)

        # ── Win condition ────────────────────────────────────────────
        if not bricks:
            pygame.mixer.music.stop()
            tracker.stop()
            pygame.mouse.set_visible(True)
            pygame.event.set_grab(False)
            if win_screen(level):
                return run_game(level)
            return

        # ── Draw ─────────────────────────────────────────────────────
        if sm.motion_blur_enabled:
            fade = pygame.Surface((sm.WIDTH, sm.HEIGHT), pygame.SRCALPHA)
            fade.fill((0, 0, 0, 60))
            blur_surf.blit(fade, (0, 0))
            sm.screen.blit(blur_surf, (0, 0))
        else:
            if level_bg:
                sm.screen.blit(level_bg, (0, 0))
            else:
                sm.screen.fill((0, 0, 0))

        bricks.draw(sm.screen)
        powerups.draw(sm.screen)
        extra_balls.draw(sm.screen)
        pygame.sprite.Group(ball).draw(sm.screen)
        sm.screen.blit(paddle.image, paddle.rect)

        # HUD — lives and level
        hud_font   = pygame.font.SysFont("Arial", int(16 * sm.SCALE_Y), bold=True)
        lives_text = sm.font.render(f"Lives: {lives}", True, WHITE)
        sm.screen.blit(lives_text, (10, 10))
        level_text = sm.font.render(f"Level: {level}", True, WHITE)
        sm.screen.blit(level_text, (sm.WIDTH - level_text.get_width() - 10, 10))

        # HUD — hand control indicator
        if sm.hand_control:
            pinch_x = tracker.get_pinch_x()
            dot_col = (0, 255, 80) if pinch_x is not None else (255, 60, 60)
            pygame.draw.circle(sm.screen, dot_col, (sm.WIDTH // 2, int(14 * sm.SCALE_Y)), int(7 * sm.SCALE_Y))
            cam_txt = hud_font.render("HAND" if pinch_x is not None else "NO HAND", True, dot_col)
            sm.screen.blit(cam_txt, cam_txt.get_rect(midtop=(sm.WIDTH // 2, int(24 * sm.SCALE_Y))))

        # HUD — active powerup timers shown bottom-left
        now = time.time()
        POWERUP_COLORS_HUD = {
            "wide_paddle": (50,  180, 255),
            "slow_ball":   (255, 80,  80 ),
            "multi_ball":  (255, 220, 0  ),
            "fireball":    (255, 120, 30 ),
        }
        POWERUP_NAMES = {
            "wide_paddle": "WIDE PADDLE",
            "slow_ball":   "SLOW BALL",
            "multi_ball":  "MULTI BALL",
            "fireball":    "FIREBALL",
        }
        hud_y = sm.HEIGHT - int(30 * sm.SCALE_Y)
        for kind, expiry in active_powerups.items():
            if expiry is None:
                continue
            remaining = max(0.0, expiry - now)
            col  = POWERUP_COLORS_HUD.get(kind, WHITE)
            name = POWERUP_NAMES.get(kind, kind)
            txt  = hud_font.render(f"{name}  {remaining:.1f}s", True, col)
            sm.screen.blit(txt, (10, hud_y))
            hud_y -= int(22 * sm.SCALE_Y)

        # Save current frame into blur_surf so next frame has the trail
        if sm.motion_blur_enabled:
            blur_surf.blit(sm.screen, (0, 0))

        pygame.display.flip()