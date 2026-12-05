#!/usr/bin/env python3
"""
Simple test for 1000 WS2812/WS2811 fairy lights on a Raspberry Pi (Pi 4 or older).
Data on GPIO18 (physical pin 12). Run with:  sudo python3 test_leds.py
Press Ctrl+C at any time to stop; the lights turn off on exit.
"""

import time
import board
import neopixel

NUM_LEDS = 1000
BRIGHTNESS = 0.05          # start low; raise after checking power and wire warmth

pixels = neopixel.NeoPixel(
    board.D18, NUM_LEDS,
    brightness=BRIGHTNESS,
    auto_write=False,
    pixel_order=neopixel.GRB,   # if red shows as green, change to neopixel.RGB
)


def off():
    pixels.fill((0, 0, 0))
    pixels.show()


def first_few(color, count=10, wait=3):
    """Light only the first few LEDs: confirms data reaches the string at all."""
    print(f"Step 1: first {count} LEDs on")
    off()
    for i in range(count):
        pixels[i] = color
    pixels.show()
    time.sleep(wait)


def solid_colors(wait=2):
    """Solid red, green, blue: confirms the color order is right."""
    for name, color in [("red", (255, 0, 0)), ("green", (0, 255, 0)), ("blue", (0, 0, 255))]:
        print(f"Step 2: all {name}")
        pixels.fill(color)
        pixels.show()
        time.sleep(wait)


def chase(color=(255, 120, 30), width=20, step=10):
    """A block of light runs down the whole string: watch for where it stops or glitches."""
    print("Step 3: chase down the string")
    for start in range(0, NUM_LEDS, step):
        pixels.fill((0, 0, 0))
        for i in range(start, min(start + width, NUM_LEDS)):
            pixels[i] = color
        pixels.show()
    off()


def white_check(wait=10):
    """Full white: look for yellowing toward the far end (voltage drop)."""
    print(f"Step 4: white for {wait}s, check the far end for yellowing")
    pixels.fill((255, 255, 255))
    pixels.show()
    time.sleep(wait)


def wheel(pos):
    """Color wheel: 0-255 in, (r, g, b) out."""
    if pos < 85:
        return (255 - pos * 3, pos * 3, 0)
    if pos < 170:
        pos -= 85
        return (0, 255 - pos * 3, pos * 3)
    pos -= 170
    return (pos * 3, 0, 255 - pos * 3)


def rainbow(cycles=2):
    """Moving rainbow across the string."""
    print("Step 5: rainbow")
    for j in range(0, 256 * cycles, 8):
        for i in range(NUM_LEDS):
            pixels[i] = wheel((i * 256 // NUM_LEDS + j) & 255)
        pixels.show()


if __name__ == "__main__":
    try:
        first_few((255, 0, 0))
        solid_colors()
        chase()
        white_check()
        rainbow()
        print("Done")
    except KeyboardInterrupt:
        print("Stopped")
    finally:
        off()