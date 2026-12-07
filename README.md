# Pikachu - Python Turtle Character

A Pikachu-inspired character drawn and animated with Python's built-in `turtle` module.
Made for **Programming for Artificial Intelligence - Individual Assignment 02 ("Create Your Own Character")**,
Department of Artificial Intelligence, University of Kotli, Azad Jammu and Kashmir.

![Pikachu idle](screenshots/idle.png)

## Features

- Pikachu drawn only with turtle shapes (circles, ellipses, polygons and lines)
- Idle animations: breathing, blinking, tail wagging, ear twitching and a swaying scarf
- Keyboard control (arrow keys) and mouse control (click to walk)
- Voice key: "Pika Pika!" with an opening mouth and a sound
- Two special abilities: **Thunderbolt** and **Quick Attack**
- Sound effects created by the program itself, with a mute key
- Our own twist: a blue scarf, a shadow that follows Pikachu, and a sky that flashes during Thunderbolt

## Controls

| Input | Action |
|---|---|
| Arrow keys | Walk (hold to keep moving) |
| Mouse click | Pikachu walks to the clicked position |
| `V` | Voice: "Pika Pika!" |
| `T` | Thunderbolt ability |
| `Q` | Quick Attack ability |
| `M` | Mute / unmute sound |

If the keys do not respond, click once inside the window.

## How to run

1. Install [Python 3](https://www.python.org/downloads/) (3.8 or newer). On Windows, tick **Add Python to PATH** during installation.
   The `turtle` module is included, so nothing else needs to be installed.
2. Download this repository (green **Code** button, then **Download ZIP**) and extract it, or clone it:
   ```
   git clone https://github.com/YOUR-USERNAME/pikachu-turtle.git
   cd pikachu-turtle
   ```
3. Run the program:
   ```
   python pikachu.py
   ```

The sound files are created automatically in a `sounds` folder the first time the program runs.
To use your own voice, replace `sounds/pika.wav` with your own recording.

On Linux, sound uses the `aplay` tool (package `alsa-utils`). On macOS it uses `afplay`.
If sound is not available, the program still works without it.

## Project structure

```
pikachu-turtle/
|-- pikachu.py        # the complete program
|-- README.md         # this file
|-- report.pdf        # assignment report
|-- report.tex        # LaTeX source of the report
|-- screenshots/      # screenshots used in the report
`-- sounds/           # created automatically on first run
```

## Screenshots

| Thunderbolt | Quick Attack |
|---|---|
| ![Thunderbolt](screenshots/thunderbolt.png) | ![Quick Attack](screenshots/quickattack.png) |

| Voice | Mouse control |
|---|---|
| ![Voice](screenshots/voice.png) | ![Mouse](screenshots/mouse.png) |

## Author

Your Full Name - BSAI, 4th Semester (Session 2024-2028)

## Note

This is a fan-made educational project. Pikachu and Pokemon are trademarks of Nintendo, Creatures Inc. and GAME FREAK inc.
This project is not affiliated with or endorsed by them.
