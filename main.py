#!/usr/bin/env python3
"""
Simple test for 1000 WS2812/WS2811 fairy lights on a Raspberry Pi (Pi 4 or older).
Works on Python 3.7+. Uses the rpi_ws281x library directly (no Adafruit Blinka).
Data on GPIO18 (physical pin 12). Run with:  sudo python3 test_leds_py37.py
Press Ctrl+C at any time to stop; the lights turn off on exit.
"""

from time import sleep
from rpi_ws281x import PixelStrip, Color, ws
import colorsys
from http.server import BaseHTTPRequestHandler, HTTPServer

NUM_LEDS = 1000
LED_PIN = 18               # GPIO18, physical pin 12
LED_FREQ_HZ = 800000       # WS2811/WS2812 signal speed
LED_DMA = 10               # DMA channel (10 is the safe default)
LED_INVERT = False         # True only if using an inverting level shifter
LED_CHANNEL = 0            # channel 0 for GPIO18
BRIGHTNESS = 7            # 0-255; 13 is about 5%. Raise after checking power and wire warmth
STRIP_TYPE = ws.WS2811_STRIP_GRB   # if red shows as green, change to ws.WS2811_STRIP_RGB

strip = PixelStrip(NUM_LEDS, LED_PIN, LED_FREQ_HZ, LED_DMA,
                   LED_INVERT, BRIGHTNESS, LED_CHANNEL, STRIP_TYPE)
strip.begin()


class SimpleHandler(BaseHTTPRequestHandler):
    def do_GET(self):
        self.send_response(200)
        self.send_header("Content-type", "text/html")
        self.end_headers()
        self.wfile.write(b"<h1>Hello from Python!</h1>")

def hsv(h,s,v):
    r, g, b = colorsys.hsv_to_rgb(h / 360.0, s / 100.0, v / 100.0)
    return Color(round(r * 255), round(g * 255), round(b * 255))

def fill(r, g, b):
    c = Color(r, g, b)
    for i in range(NUM_LEDS):
        strip.setPixelColor(i, c)
    strip.show()


def off():
    fill(0, 0, 0)

def blink(num,delay):
    for i in range(num):
        fill(255,255,255)
        sleep(delay)
        fill(0, 0, 0)
        sleep(delay)

def rainbow(time,len,speed):
    for t in range(time*30):
        for i in range(NUM_LEDS):
            c = hsv((t*speed+i*len)%360,100,100)
            strip.setPixelColor(i, c)
        strip.show()

if __name__ == "__main__":
    server = HTTPServer(("127.0.0.1", 8080), SimpleHandler)
    print("Serving on http://127.0.0.1:8080")
    server.serve_forever()
    try:
        rainbow(100,20,4)
        print("Done")
    except KeyboardInterrupt:
        print("Stopped")
    finally:
        off()