"""
Pikachu - Python Turtle Character
Programming for Artificial Intelligence - Individual Assignment 02

A Pikachu-inspired character drawn only with the turtle module.

CONTROLS
    Arrow keys   : walk around
    V            : voice ("Pika Pika!")
    T            : Thunderbolt ability
    Q            : Quick Attack ability (fast dash)
    Mouse click  : Pikachu walks to the clicked spot
    M            : mute / unmute sound

HOW TO RUN
    python pikachu.py
The sound files are created automatically in a folder called "sounds".
(To use your own voice, replace sounds/pika.wav with your own recording.)
"""

import math
import os
import random
import struct
import subprocess
import sys
import tkinter
import turtle
import wave

# ---------------------------------------------------------------
# Settings
# ---------------------------------------------------------------
WIDTH, HEIGHT = 800, 700       # window size
FRAME_MS = 40                  # time between frames (25 frames per second)
WALK_SPEED = 7                 # pixels per frame when an arrow key is held
CLICK_SPEED = 8                # pixels per frame when walking to a click
DASH_SPEED = 30                # pixels per frame during Quick Attack
DASH_FRAMES = 14               # how long Quick Attack lasts
VOICE_FRAMES = 26              # how long "Pika Pika!" is shown
THUNDER_FRAMES = 32            # how long Thunderbolt lasts

# Limits that keep Pikachu inside the window
MIN_X, MAX_X = -260, 260
MIN_Y, MAX_Y = -130, 100

# Colours
BG_DAY = "#cdeffd"
BG_FLASH = "#fff6b0"
GRASS = "#8fd36b"
YELLOW = "#ffd93b"
RED = "#e63946"
BLUE = "#2a6fdb"
BROWN = "#7b4a12"
BLACK = "black"
WHITE = "white"

# ---------------------------------------------------------------
# Sound (created with Python's standard library, no extra install)
# ---------------------------------------------------------------
RATE = 22050
SOUND_DIR = os.path.join(os.path.dirname(os.path.abspath(__file__)), "sounds")
PIKA_WAV = os.path.join(SOUND_DIR, "pika.wav")
THUNDER_WAV = os.path.join(SOUND_DIR, "thunder.wav")
DASH_WAV = os.path.join(SOUND_DIR, "dash.wav")


def tone(f_start, f_end, seconds, volume=0.6):
    """A short beep whose pitch slides from f_start to f_end."""
    count = int(RATE * seconds)
    phase = 0.0
    samples = []
    for i in range(count):
        progress = i / count
        freq = f_start + (f_end - f_start) * progress
        phase += 2 * math.pi * freq / RATE
        envelope = math.sin(math.pi * progress) ** 0.6   # fade in and out
        value = math.sin(phase) + 0.35 * math.sin(2 * phase)
        samples.append(volume * envelope * value / 1.35)
    return samples


def silence(seconds):
    return [0.0] * int(RATE * seconds)


def rumble(seconds, volume=0.7):
    """Crackling thunder: random noise plus a low rumble that fades out."""
    count = int(RATE * seconds)
    samples = []
    for i in range(count):
        fade = (1 - i / count) ** 2
        low = math.sin(2 * math.pi * 70 * i / RATE)
        hiss = random.uniform(-1, 1)
        samples.append(volume * fade * (0.6 * hiss + 0.4 * low))
    return samples


def save_wav(path, samples):
    with wave.open(path, "wb") as f:
        f.setnchannels(1)
        f.setsampwidth(2)
        f.setframerate(RATE)
        data = b"".join(
            struct.pack("<h", int(max(-1.0, min(1.0, s)) * 32767))
            for s in samples
        )
        f.writeframes(data)


def make_sounds():
    """Create the three sound files the first time the program runs."""
    os.makedirs(SOUND_DIR, exist_ok=True)

    if not os.path.exists(PIKA_WAV):
        pika = []
        for pitch in (1.0, 1.12):                      # "Pi-ka  Pi-ka"
            pika += tone(900 * pitch, 1700 * pitch, 0.13) + silence(0.02)
            pika += tone(1500 * pitch, 1000 * pitch, 0.17) + silence(0.12)
        save_wav(PIKA_WAV, pika)

    if not os.path.exists(THUNDER_WAV):
        save_wav(THUNDER_WAV, rumble(1.0))

    if not os.path.exists(DASH_WAV):
        save_wav(DASH_WAV, tone(400, 1800, 0.25, 0.5))


def play_sound(path):
    """Play a wav file without freezing the animation."""
    if muted or not os.path.exists(path):
        return
    try:
        if sys.platform.startswith("win"):
            import winsound
            winsound.PlaySound(path, winsound.SND_FILENAME | winsound.SND_ASYNC)
        elif sys.platform == "darwin":
            subprocess.Popen(["afplay", path])
        else:
            subprocess.Popen(["aplay", "-q", path],
                             stderr=subprocess.DEVNULL)
    except Exception:
        pass    # if sound is not available the game still works


# ---------------------------------------------------------------
# Screen and pen
# ---------------------------------------------------------------
screen = turtle.Screen()
screen.title("Pikachu  |  Arrows: move   V: voice   T: Thunderbolt   "
             "Q: Quick Attack   Click: walk   M: mute")
screen.setup(WIDTH, HEIGHT)
screen.bgcolor(BG_DAY)
screen.tracer(0)               # we redraw manually, so animation is smooth

pen = turtle.Turtle()
pen.hideturtle()
pen.speed(0)

# ---------------------------------------------------------------
# Game state (changes while the program runs)
# ---------------------------------------------------------------
ox, oy = 0, -40                # Pikachu position
facing = 1                     # 1 = tail on the right, -1 = tail on the left
frame = 0                      # frame counter, drives every animation
bob = 0.0                      # small up/down breathing movement
muted = False
keys_down = set()              # arrow keys currently held down
target = None                  # (x, y) set by a mouse click
voice_timer = 0
thunder_timer = 0
dash_timer = 0
notice_text = ""
notice_timer = 0
current_bg = BG_DAY


# ---------------------------------------------------------------
# Drawing helpers
# Pikachu is drawn with coordinates relative to (0, 0). pt() converts
# them to real screen positions, so moving Pikachu only means changing
# ox and oy. Multiplying x by "facing" mirrors the whole character.
# ---------------------------------------------------------------
def pt(x, y):
    return (x * facing + ox, y + oy + bob)


def convert(point, relative):
    return pt(*point) if relative else point


def circle(x, y, r, fill, outline=BLACK, width=2, relative=True):
    """Filled circle with its centre at (x, y)."""
    px, py = convert((x, y - r), relative)
    pen.penup()
    pen.goto(px, py)
    pen.setheading(0)
    pen.pendown()
    pen.pensize(width)
    pen.pencolor(outline)
    pen.fillcolor(fill)
    pen.begin_fill()
    pen.circle(r)
    pen.end_fill()


def polygon(points, fill, outline=BLACK, width=2, relative=True):
    pen.penup()
    pen.goto(convert(points[0], relative))
    pen.pendown()
    pen.pensize(width)
    pen.pencolor(outline)
    pen.fillcolor(fill)
    pen.begin_fill()
    for p in points[1:]:
        pen.goto(convert(p, relative))
    pen.goto(convert(points[0], relative))
    pen.end_fill()


def ellipse(x, y, rx, ry, fill, outline=BLACK, width=2, relative=True):
    """An ellipse built from 24 points (turtle only has circles)."""
    points = []
    for i in range(24):
        angle = 2 * math.pi * i / 24
        points.append((x + rx * math.cos(angle), y + ry * math.sin(angle)))
    polygon(points, fill, outline, width, relative)


def stroke(points, width, color, relative=True):
    """A thick line through several points."""
    pen.penup()
    pen.goto(convert(points[0], relative))
    pen.pendown()
    pen.pensize(width)
    pen.pencolor(color)
    for p in points[1:]:
        pen.goto(convert(p, relative))


def along(a, b, fraction):
    """The point that is 'fraction' of the way from a to b."""
    return (a[0] + (b[0] - a[0]) * fraction, a[1] + (b[1] - a[1]) * fraction)


# ---------------------------------------------------------------
# Drawing the scene
# ---------------------------------------------------------------
def draw_background():
    polygon([(-400, -350), (400, -350), (400, -255), (-400, -255)],
            GRASS, GRASS, 1, relative=False)
    circle(300, 270, 40, "#ffe066", "#ffe066", 1, relative=False)      # sun
    for cx, cy in ((-260, 260), (-225, 272), (-190, 260), (-225, 250)):
        circle(cx, cy, 24, WHITE, WHITE, 1, relative=False)           # cloud


def draw_shadow():
    squash = 1 - bob / 40          # shadow gets smaller when Pikachu bobs up
    ellipse(ox, oy - 122, 62 * squash, 10 * squash, "#6fb552", "#6fb552",
            1, relative=False)


def draw_tail():
    wag = 12 * math.sin(frame * 0.22)           # tail wags left and right
    zigzag = [(45, -55), (95, -15), (70, 10), (120, 55), (100, 75), (135, 120)]
    moving = [(x + wag * (y + 60) / 180, y) for x, y in zigzag]
    stroke(moving, 26, BLACK)                   # black outline
    stroke(moving, 20, YELLOW)                  # yellow tail
    stroke([moving[0], along(moving[0], moving[1], 0.3)], 20, BROWN)


def draw_ear(side, twitch):
    """side = -1 for the left ear, +1 for the right ear."""
    base_out = (side * 50, 92)
    base_in = (side * 10, 112)
    tip = (side * (85 + twitch), 190)
    polygon([base_out, tip, base_in], YELLOW)
    polygon([tip, along(tip, base_out, 0.32), along(tip, base_in, 0.32)],
            BLACK)                              # black ear tip


def draw_eye(x, blinking):
    if blinking:
        stroke([(x - 9, 72), (x + 9, 72)], 3, BLACK)
    else:
        circle(x, 72, 10, BLACK)
        circle(x + 3, 76, 3.5, WHITE, WHITE, 1)  # shine in the eye


def draw_mouth(talking):
    if talking:
        ellipse(0, 42, 10, 8, "#7a1f2b")
        ellipse(0, 38, 6, 3, "#ff8fa3", "#ff8fa3", 1)
    else:
        stroke([(-14, 50), (-7, 43), (0, 50), (7, 43), (14, 50)], 2, BLACK)


def draw_scarf():
    """Our own twist: a blue scarf whose loose end sways."""
    sway = 6 * math.sin(frame * 0.15 + 1)
    polygon([(-50, 12), (50, 12), (46, -8), (-46, -8)], BLUE)
    polygon([(18, -6), (42, -8), (46 + sway, -48), (22 + sway, -52)], BLUE)
    stroke([(-30, 2), (30, 2)], 2, WHITE)       # white stripe


def draw_pikachu():
    # Small animations that use conditions on the frame counter
    blinking = (frame % 70) < 4                          # blink every ~3 s
    twitch = 7 * math.sin(frame * 0.5) if frame % 110 < 18 else 0
    talking = (voice_timer > 0 or thunder_timer > 0) and (frame // 3) % 2 == 0
    arm_move = 3 * math.sin(frame * 0.2)

    draw_tail()
    draw_ear(-1, twitch)
    draw_ear(1, twitch)

    circle(0, -45, 58, YELLOW)                           # body
    ellipse(-35, -102, 20, 11, YELLOW)                   # feet
    ellipse(35, -102, 20, 11, YELLOW)
    circle(-55, -35 + arm_move, 13, YELLOW)              # arms
    circle(55, -35 - arm_move, 13, YELLOW)

    circle(0, 60, 58, YELLOW)                            # head

    # Cheeks glow bigger during Thunderbolt
    cheek = 13 + (4 if thunder_timer > 0 and frame % 2 == 0 else 0)
    circle(-46, 44, cheek, RED)
    circle(46, 44, cheek, RED)

    draw_eye(-26, blinking)
    draw_eye(26, blinking)
    circle(0, 57, 3, BLACK)                              # nose
    draw_mouth(talking)
    draw_scarf()


def draw_speed_lines():
    """White-blue lines behind Pikachu during Quick Attack."""
    for i in range(6):
        y = -70 + i * 38
        stroke([(85 + random.randint(0, 20), y),
                (190 + random.randint(0, 40), y)], 4, "#6c8fb3")


def draw_thunderbolt():
    """Jagged lightning bolts in every direction (random every frame)."""
    cx, cy = ox, oy + 50
    bolts = []
    for angle in range(10, 360, 40):
        x = cx + 75 * math.cos(math.radians(angle))
        y = cy + 75 * math.sin(math.radians(angle))
        points = [(x, y)]
        for _ in range(8):
            direction = math.radians(angle + random.randint(-40, 40))
            x += 42 * math.cos(direction)
            y += 42 * math.sin(direction)
            points.append((x, y))
        bolts.append(points)

    for width, color in ((8, "#ffd60a"), (3, WHITE)):    # glow, then core
        for points in bolts:
            stroke(points, width, color, relative=False)


def current_speech():
    """Text shown above Pikachu (the most important message first)."""
    if thunder_timer > 0:
        return "Thunderbolt!  Pika-chuuu!"
    if dash_timer > 0:
        return "Quick Attack!"
    if voice_timer > 0:
        return "Pika Pika!"
    if notice_timer > 0:
        return notice_text
    return ""


def draw_texts():
    speech = current_speech()
    if speech:
        pen.penup()
        pen.goto(ox, oy + 205)
        pen.pencolor("#d6336c")
        pen.write(speech, align="center", font=("Arial", 20, "bold"))

    pen.penup()
    pen.goto(0, 318)
    pen.pencolor("#333333")
    pen.write("Arrows: move   V: voice   T: Thunderbolt   Q: Quick Attack"
              "   Click: walk   M: mute",
              align="center", font=("Arial", 11, "normal"))


def render():
    global current_bg
    # The sky flashes yellow while Thunderbolt is active
    wanted = BG_FLASH if (thunder_timer > 0 and frame % 6 < 3) else BG_DAY
    if wanted != current_bg:
        screen.bgcolor(wanted)
        current_bg = wanted

    pen.clear()
    draw_background()
    draw_shadow()
    draw_pikachu()
    if dash_timer > 0:
        draw_speed_lines()
    if thunder_timer > 0:
        draw_thunderbolt()
    draw_texts()
    screen.update()


# ---------------------------------------------------------------
# Game logic (runs once every frame)
# ---------------------------------------------------------------
def clamp(value, low, high):
    return max(low, min(high, value))


def update_state():
    global ox, oy, facing, bob, target
    global voice_timer, thunder_timer, dash_timer, notice_timer

    bob = 4 * math.sin(frame * 0.15)                     # breathing

    # Movement from the arrow keys
    dx = dy = 0
    if "Left" in keys_down:
        dx -= WALK_SPEED
    if "Right" in keys_down:
        dx += WALK_SPEED
    if "Up" in keys_down:
        dy += WALK_SPEED
    if "Down" in keys_down:
        dy -= WALK_SPEED

    if dx or dy:
        target = None                                    # keys cancel a click
        ox += dx
        oy += dy
    elif target is not None:                             # walk to the click
        distance = math.hypot(target[0] - ox, target[1] - oy)
        if distance <= CLICK_SPEED:
            ox, oy = target
            target = None
        else:
            dx = (target[0] - ox) / distance * CLICK_SPEED
            dy = (target[1] - oy) / distance * CLICK_SPEED
            ox += dx
            oy += dy

    # The tail always stays behind Pikachu
    if dx > 0:
        facing = -1
    elif dx < 0:
        facing = 1

    # Quick Attack: a fast dash in the direction Pikachu is facing
    if dash_timer > 0:
        ox += -facing * DASH_SPEED
        dash_timer -= 1

    ox = clamp(ox, MIN_X, MAX_X)
    oy = clamp(oy, MIN_Y, MAX_Y)

    # Count down the effect timers
    if voice_timer > 0:
        voice_timer -= 1
    if thunder_timer > 0:
        thunder_timer -= 1
    if notice_timer > 0:
        notice_timer -= 1


def game_loop():
    global frame
    try:
        frame += 1
        update_state()
        render()
        screen.ontimer(game_loop, FRAME_MS)
    except (turtle.Terminator, tkinter.TclError):
        pass                                             # window was closed


# ---------------------------------------------------------------
# User input
# ---------------------------------------------------------------
def key_down(key):
    keys_down.add(key)


def key_up(key):
    keys_down.discard(key)


def do_voice():
    global voice_timer
    voice_timer = VOICE_FRAMES
    play_sound(PIKA_WAV)


def do_thunderbolt():
    global thunder_timer
    thunder_timer = THUNDER_FRAMES
    play_sound(THUNDER_WAV)


def do_quick_attack():
    global dash_timer
    if dash_timer == 0:
        dash_timer = DASH_FRAMES
        play_sound(DASH_WAV)


def toggle_mute():
    global muted, notice_text, notice_timer
    muted = not muted
    notice_text = "Sound OFF" if muted else "Sound ON"
    notice_timer = 30


def on_click(x, y):
    global target
    target = (clamp(x, MIN_X, MAX_X), clamp(y - 30, MIN_Y, MAX_Y))


def bind_letter(letter, function):
    """Bind a letter key so it works with or without Caps Lock."""
    screen.onkeypress(function, letter.lower())
    screen.onkeypress(function, letter.upper())


def main():
    make_sounds()

    for key in ("Up", "Down", "Left", "Right"):
        screen.onkeypress(lambda k=key: key_down(k), key)
        screen.onkeyrelease(lambda k=key: key_up(k), key)

    bind_letter("v", do_voice)
    bind_letter("t", do_thunderbolt)
    bind_letter("q", do_quick_attack)
    bind_letter("m", toggle_mute)
    screen.onclick(on_click)

    screen.listen()
    game_loop()
    screen.mainloop()


if __name__ == "__main__":
    main()