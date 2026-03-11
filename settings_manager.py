# settings_manager.py — Global game state, pygame init, settings I/O

import pygame
import json
import os
import cv2
import random

from constants import RESOLUTIONS, FPS

# ── Load / Save ────────────────────────────────────────────────────────────────
def load_settings():
    if os.path.exists("settings.json"):
        with open("settings.json", "r") as f:
            return json.load(f)
    return {}   # empty — will be filled after pygame init detects monitor

def save_settings(data):
    with open("settings.json", "w") as f:
        json.dump(data, f)

# ── Pygame init FIRST so we can query monitor size ─────────────────────────────
pygame.init()
pygame.mixer.init()

def _best_resolution():
    """Pick the largest RESOLUTIONS entry that fits the monitor."""
    info = pygame.display.Info()
    mw, mh = info.current_w, info.current_h
    for w, h in reversed(RESOLUTIONS):   # largest first
        if w <= mw and h <= mh:
            return w, h
    return RESOLUTIONS[0]   # fallback 800×600

# ── Load settings, fill defaults from monitor ─────────────────────────────────
settings      = load_settings()
_default_w, _default_h = _best_resolution()
_default_res  = f"{_default_w}x{_default_h}"

WIDTH, HEIGHT   = map(int, settings.get("resolution", _default_res).split("x"))
# If saved resolution is larger than the monitor, fall back to best fit
_info = pygame.display.Info()
if WIDTH > _info.current_w or HEIGHT > _info.current_h:
    WIDTH, HEIGHT = _best_resolution()
    settings["resolution"] = f"{WIDTH}x{HEIGHT}"
    save_settings(settings)
fullscreen      = settings.get("fullscreen",      False)
vsync           = settings.get("vsync",           False)
master_volume   = settings.get("master_volume",   1.0)
mute_on_unfocus = settings.get("mute_on_unfocus", False)
hand_control    = settings.get("hand_control",    False)

# Persist defaults if first run
if "resolution" not in settings:
    settings["resolution"]      = f"{WIDTH}x{HEIGHT}"
    settings["fullscreen"]      = fullscreen
    settings["vsync"]           = vsync
    settings["master_volume"]   = master_volume
    settings["mute_on_unfocus"] = mute_on_unfocus
    settings["hand_control"]    = hand_control
    save_settings(settings)

motion_blur_enabled = True

# SCALE relative to 800×600 reference — used for UI sizing only, NOT for game logic
SCALE_X = WIDTH  / 800
SCALE_Y = HEIGHT / 600

# ── Create window with pygame.SCALED so it letterboxes like CS2 ───────────────
# The game renders at WIDTH×HEIGHT internally. pygame.SCALED stretches it to
# fill the monitor window while preserving aspect ratio with black bars.
_flags = pygame.SCALED | pygame.HWSURFACE | pygame.DOUBLEBUF
screen = pygame.display.set_mode(
    (WIDTH, HEIGHT),
    _flags | (pygame.FULLSCREEN if fullscreen else 0)
)
pygame.display.set_caption("Brick Breaker")
clock = pygame.time.Clock()

font     = pygame.font.SysFont(None, int(36 * SCALE_Y))
big_font = pygame.font.SysFont(None, int(72 * SCALE_Y))

try:
    background_img = pygame.image.load("image.png")
    background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))
except Exception:
    background_img = pygame.Surface((WIDTH, HEIGHT))
    background_img.fill((10, 10, 30))

pygame.mixer.music.set_volume(master_volume)

# ── Settings state ─────────────────────────────────────────────────────────────
current_resolution_index = (
    RESOLUTIONS.index((WIDTH, HEIGHT)) if (WIDTH, HEIGHT) in RESOLUTIONS else 2
)
left_key  = pygame.K_LEFT
right_key = pygame.K_RIGHT
rebinding = None

# ── Menu video ─────────────────────────────────────────────────────────────────
_video_files = ["mainmenuvideo.mp4", "mainmenuvideo2.mp4"]
video = cv2.VideoCapture(random.choice(_video_files))
if not video.isOpened():
    video = None
else:
    video.set(cv2.CAP_PROP_POS_FRAMES, 0)

# ── update_resolution ──────────────────────────────────────────────────────────
def update_resolution(index, fullscreen_flag):
    """Apply a new resolution, rebuild the screen, fonts, and background."""
    global WIDTH, HEIGHT, screen, SCALE_X, SCALE_Y, background_img
    global font, big_font, fullscreen, settings

    settings["resolution"] = f"{RESOLUTIONS[index][0]}x{RESOLUTIONS[index][1]}"
    settings["fullscreen"] = fullscreen_flag
    save_settings(settings)

    WIDTH, HEIGHT = RESOLUTIONS[index]
    fullscreen    = fullscreen_flag
    SCALE_X = WIDTH  / 800
    SCALE_Y = HEIGHT / 600

    _f = pygame.SCALED | pygame.HWSURFACE | pygame.DOUBLEBUF
    screen = pygame.display.set_mode(
        (WIDTH, HEIGHT),
        _f | (pygame.FULLSCREEN if fullscreen_flag else 0)
    )

    try:
        background_img = pygame.image.load("image.png")
        background_img = pygame.transform.scale(background_img, (WIDTH, HEIGHT))
    except Exception:
        background_img = pygame.Surface((WIDTH, HEIGHT))
        background_img.fill((10, 10, 30))

    font     = pygame.font.SysFont(None, int(36 * SCALE_Y))
    big_font = pygame.font.SysFont(None, int(72 * SCALE_Y))
