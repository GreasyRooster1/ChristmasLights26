#!/usr/bin/env python3
"""
Simple test for 1000 WS2812/WS2811 fairy lights on a Raspberry Pi (Pi 4 or older).
Works on Python 3.7+. Uses the rpi_ws281x library directly (no Adafruit Blinka).
Data on GPIO18 (physical pin 12). Run with:  sudo python3 test_leds_py37.py
Press Ctrl+C at any time to stop; the lights turn off on exit.
"""

import time
from rpi_ws281x import PixelStrip, Color, ws

NUM_LEDS = 1000
LED_PIN = 18               # GPIO18, physical pin 12
LED_FREQ_HZ = 800000       # WS2811/WS2812 signal speed
LED_DMA = 10               # DMA channel (10 is the safe default)
LED_INVERT = False         # True only if using an inverting level shifter
LED_CHANNEL = 0            # channel 0 for GPIO18
BRIGHTNESS = 13            # 0-255; 13 is about 5%. Raise after checking power and wire warmth
STRIP_TYPE = ws.WS2811_STRIP_GRB   # if red shows as green, change to ws.WS2811_STRIP_RGB

strip = PixelStrip(NUM_LEDS, LED_PIN, LED_FREQ_HZ, LED_DMA,
                   LED_INVERT, BRIGHTNESS, LED_CHANNEL, STRIP_TYPE)
strip.begin()


def fill(r, g, b):
    c = Color(r, g, b)
    for i in range(NUM_LEDS):
        strip.setPixelColor(i, c)


def off():
    fill(0, 0, 0)
    strip.show()


def first_few(r, g, b, count=10, wait=3):
    """Light only the first few LEDs: confirms data reaches the string at all."""
    print("Step 1: first {} LEDs on".format(count))
    fill(0, 0, 0)
    c = Color(r, g, b)
    for i in range(count):
        strip.setPixelColor(i, c)
    strip.show()
    time.sleep(wait)


def solid_colors(wait=2):
    """Solid red, green, blue: confirms the color order is right."""
    for name, rgb in [("red", (255, 0, 0)), ("green", (0, 255, 0)), ("blue", (0, 0, 255))]:
        print("Step 2: all {}".format(name))
        fill(*rgb)
        strip.show()
        time.sleep(wait)


def chase(r=255, g=120, b=30, width=20, step=10):
    """A block of light runs down the whole string: watch for where it stops or glitches."""
    print("Step 3: chase down the string")
    c = Color(r, g, b)
    for start in range(0, NUM_LEDS, step):
        fill(0, 0, 0)
        for i in range(start, min(start + width, NUM_LEDS)):
            strip.setPixelColor(i, c)
        strip.show()
    off()


def white_check(wait=10):
    """Full white: look for yellowing toward the far end (voltage drop)."""
    print("Step 4: white for {}s, check the far end for yellowing".format(wait))
    fill(255, 255, 255)
    strip.show()
    time.sleep(wait)


def wheel(pos):
    """Color wheel: 0-255 in, Color out."""
    if pos < 85:
        return Color(255 - pos * 3, pos * 3, 0)
    if pos < 170:
        pos -= 85
        return Color(0, 255 - pos * 3, pos * 3)
    pos -= 170
    return Color(pos * 3, 0, 255 - pos * 3)


def rainbow(cycles=2):
    """Moving rainbow across the string."""
    print("Step 5: rainbow")
    for j in range(0, 256 * cycles, 8):
        for i in range(NUM_LEDS):
            strip.setPixelColor(i, wheel((i * 256 // NUM_LEDS + j) & 255))
        strip.show()


if __name__ == "__main__":
    try:
        first_few(255, 0, 0)
        solid_colors()
        chase()
        white_check()
        rainbow()
        print("Done")
    except KeyboardInterrupt:
        print("Stopped")
    finally:
        off()