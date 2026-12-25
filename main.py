#!/usr/bin/env python3

import json
import threading
from math import sin
from time import sleep
from rpi_ws281x import PixelStrip, Color, ws
import colorsys
from http.server import ThreadingHTTPServer, BaseHTTPRequestHandler
from urllib.parse import urlparse, parse_qs
import ssl
from util import *

from shaders import shaders

NUM_LEDS = 998
LED_PIN = 18               # GPIO18, physical pin 12
LED_FREQ_HZ = 800000       # WS2811/WS2812 signal speed
LED_DMA = 10               # DMA channel (10 is the safe default)
LED_INVERT = False         # True only if using an inverting level shifter
LED_CHANNEL = 0            # channel 0 for GPIO18
BRIGHTNESS = 7
MAX_BRIGHTNESS = 255 #255
STRIP_TYPE = ws.WS2811_STRIP_GRB   # if red shows as green, change to ws.WS2811_STRIP_RGB
PORT = 8443

state = {
    "mode": "solid",
    "color": [255, 120, 30],
    "brightness": BRIGHTNESS,
    "frameCount":0,
    "selectedLight":0,
    "lightPositions":[[0,0]]*NUM_LEDS,
    "shader":"candy_cane"
}

modes = ["solid", "rainbow", "off","single","pos_test","shader","retro","firefly"]

lock = threading.Lock()
running = True

strip = PixelStrip(NUM_LEDS, LED_PIN, LED_FREQ_HZ, LED_DMA,
                   LED_INVERT, BRIGHTNESS, LED_CHANNEL, STRIP_TYPE)
strip.begin()


class Handler(BaseHTTPRequestHandler):
    def send_body(self, code, body, content_type):
        data = body.encode()
        self.send_response(code)
        self.send_header("Content-Type", content_type)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlparse(self.path)
        q = parse_qs(url.query)

        if url.path == "/":
            with open("index.html", "r", encoding="utf-8") as file:
                self.send_body(200, file.read(), "text/html; charset=utf-8")
        elif url.path == "/set":
            with lock:
                if q.get("mode", [""])[0] in modes:
                    state["mode"] = q["mode"][0]
                if q.get("shader", [""])[0] in shaders:
                    state["shader"] = q["shader"][0]
                if "color" in q:
                    try:
                        h = q["color"][0].lstrip("#")
                        state["color"] = [int(h[0:2], 16), int(h[2:4], 16), int(h[4:6], 16)]
                    except (ValueError, IndexError):
                        pass
                if "brightness" in q:
                    try:
                        b = int(q["brightness"][0])
                        state["brightness"] = max(0, min(MAX_BRIGHTNESS, b))
                    except ValueError:
                        pass
                if "selectedLight" in q:
                    try:
                        s = int(q["selectedLight"][0])
                        state["selectedLight"] = max(0, min(NUM_LEDS, s))
                    except ValueError:
                        pass
                reply = json.dumps(state)
            self.send_body(200, reply, "application/json")
        elif url.path == "/move":
            x=0
            y=0
            i=0
            if "i" in q:
                try:
                    i= int(q["i"][0])
                except (ValueError, IndexError):
                    pass
            if "x" in q:
                try:
                    x = float(q["x"][0])
                except (ValueError, IndexError):
                    pass
            if "y" in q:
                try:
                    y = float(q["y"][0])
                except (ValueError, IndexError):
                    pass
            state["lightPositions"][i] = [min(max(x,0),1),min(max(y,0),1)]
            reply = json.dumps(state)
            self.send_body(200, reply, "application/json")
        elif url.path == "/get_shaders":
            keys = shaders.keys()
            reply = json.dumps({"keys":list(keys)})
            self.send_body(200, reply, "application/json")
        elif url.path == "/save_pos":
            with open("pos.json", "w", encoding="utf-8") as f:
                json.dump(state["lightPositions"], f, indent=4)
            reply = json.dumps(state)
            self.send_body(200, reply, "application/json")
        elif url.path == "/load_pos":
            with open("pos.json", "r", encoding="utf-8") as f:
                loaded_data = json.load(f)
            state["lightPositions"] = loaded_data
            reply = json.dumps(state)
            self.send_body(200, reply, "application/json")
        else:
            self.send_body(404, "not found", "text/plain")

    def log_message(self, *args):
        pass  # keep the terminal quiet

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

def led_loop():
    while running:
        with lock:
            lightPositions = state["lightPositions"]
            shader = state["shader"]
            mode = state["mode"]
            r, g, b = state["color"]
            bright = state["brightness"]
            state["frameCount"] += 1
            frameCount = state["frameCount"]
            selectedLight = state["selectedLight"]

        strip.setBrightness(bright)
        if mode == "off":
            fill(0, 0, 0)
        elif mode == "solid":
            fill(r, g, b)
        elif mode == "rainbow":
            for i in range(NUM_LEDS):
                c = hsv((frameCount * 4 + i * 10) % 360, 100, 100)
                strip.setPixelColor(i, c)
        elif mode == "single":
            for i in range(NUM_LEDS):
                strip.setPixelColor(i, Color(0,0,0))
            strip.setPixelColor(selectedLight, Color(r, g, b))
        elif mode == "pos_test":
            for i in range(NUM_LEDS):
                strip.setPixelColor(i, Color(round(lightPositions[i][0]*255), round(lightPositions[i][1]*255),0))
        elif mode == "shader":
            for i in range(NUM_LEDS):
                x = lightPositions[i][0]
                y = lightPositions[i][1]
                if x==0 and y==0:
                    strip.setPixelColor(i,Color(0,0,0))
                    continue
                frag_color = shaders[shader](x,y,frameCount)
                strip.setPixelColor(i,frag_color)
        elif mode == "retro":
            for i in range(NUM_LEDS):
                mod = i%4
                c = Color(0,0,0)
                if mod == 0:
                    c = Color(255, 30, 0)
                if mod == 1:
                    c = Color(0, 255, 47)
                if mod == 2:
                    c = Color(38, 114, 255)
                if mod == 3:
                    c = Color(255, 226, 5)
                strip.setPixelColor(i, c)
        elif mode == "firefly":
            for i in range(NUM_LEDS):
                fireIndex = i*7727%3169/3169
                v = pow(max(sin(frameCount/40+fireIndex*2*PI)-0.4,0),6)
                c = color(166*v, 255*v, 0)
                strip.setPixelColor(i, c)
        strip.show()

        sleep(0.03 if mode == "rainbow" or mode == "shader" else 0.1)

if __name__ == "__main__":
    led_thread = threading.Thread(target=led_loop, daemon=True)
    led_thread.start()

    server = ThreadingHTTPServer(("0.0.0.0", PORT), Handler)
    context = ssl.SSLContext(ssl.PROTOCOL_TLS_SERVER)
    context.load_cert_chain(certfile="cert.pem", keyfile="key.pem")
    server.socket = context.wrap_socket(server.socket, server_side=True)
    print("Serving on port {} - open http://<pi-ip>:{} on your phone".format(PORT, PORT))
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("Stopping")
    finally:
        running = False
        led_thread.join(timeout=1)
        off()
        strip.show()
        server.server_close()