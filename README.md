# 🧱 Brick Breaker

A feature-rich Brick Breaker game built with Python and Pygame — complete with hand gesture controls via MediaPipe, powerups, motion blur, and a full settings menu.

---

## ✨ Features

- **3 Levels** — Oval, Smiley Face, and Concentric Rings brick patterns
- **5 Powerups** — Wide Paddle, Slow Ball, Extra Life, Multi Ball, Fireball
- **Hand Gesture Control** — Control the paddle by pinching your fingers via webcam (MediaPipe)
- **Motion Blur** — Smooth ball trail effect
- **Full Settings Menu** — Resolution, fullscreen, volume, motion blur, key rebinding, hand control toggle
- **Resolution Scaling** — CS2-style letterboxing via `pygame.SCALED`, auto-detects your monitor
- **Pause Menu** — Resume, Restart, Settings, Quit

---

## 🚀 Requirements

- Python 3.11
- pygame
- opencv-python
- mediapipe *(optional — only needed for hand gesture control)*

Install dependencies:
```bash
py -3.11 -m pip install pygame opencv-python mediapipe
```

---

## 📁 Required Asset Files

Place these in the same folder as the `.py` files:

| File | Used For |
|------|----------|
| `image.png` | Game/menu background |
| `settingbackground.jpg` | Settings menu background |
| `youwin.jpg` | Win screen |
| `lost.png` | Game over screen |
| `cursor.png` | Custom cursor |
| `gameicon.ico` | Window icon |
| `mainmusic.mp3` | Main menu music |
| `music.mp3` | Level 1 music |
| `music2.mp3` | Level 2 music |
| `music3.mp3` | Level 3 music |
| `mainmenuvideo.mp4` | Menu background video |
| `mainmenuvideo2.mp4` | Menu background video (alternate) |

> Assets are not included in this repo. Add your own!

---

## 🎮 How to Play

```bash
py -3.11 main.py
```

- **Mouse** — move paddle left/right
- **Left Click** — launch ball
- **ESC** — pause menu

### Powerups

| Icon | Name | Effect | Duration |
|------|------|--------|----------|
| 🔵 W | Wide Paddle | Paddle grows big | 8s |
| 🔴 S | Slow Ball | Ball slows to 45% speed | 8s |
| 🟢 + | Extra Life | +1 life instantly | Permanent |
| 🟡 M | Multi Ball | 2 extra balls spawn | 10s |
| 🟠 F | Fireball | Ball smashes through bricks | 6s |

---

## 🖐️ Hand Gesture Control

Control the paddle with your hand via webcam!

1. Install mediapipe: `py -3.11 -m pip install mediapipe`
2. Go to **Settings → Controls → Hand Gesture Control** → toggle ON
3. **Pinch** your thumb and index finger together and move your hand left/right
4. Release the pinch to stop controlling

The MediaPipe model (`hand_landmarker.task`) downloads automatically (~8MB) on first use.

To test your webcam and hand detection:
```bash
py -3.11 test_hand.py
```

---

## 📂 File Structure

```
brick_breaker/
├── main.py             # Entry point + main menu
├── game.py             # Main game loop, powerup logic
├── sprites.py          # Paddle, Ball, Brick, Powerup classes
├── screens.py          # Settings, pause, win, game over screens
├── settings_manager.py # Global state, pygame init, resolution management
├── constants.py        # Colors, FPS, resolution list
├── hand_tracker.py     # MediaPipe hand tracking background thread
└── test_hand.py        # Webcam + hand detection debug tool
```

---

## 🛠️ Built With

- [Pygame](https://www.pygame.org/)
- [OpenCV](https://opencv.org/)
- [MediaPipe](https://mediapipe.dev/)

---

## 📜 License

MIT License — do whatever you want with it!
