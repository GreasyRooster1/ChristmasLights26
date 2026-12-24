import colorsys
from rpi_ws281x import PixelStrip, Color, ws
from noise import pnoise3

PI = 3.141592653589793


def hsv(h,s,v):
    r, g, b = colorsys.hsv_to_rgb(h / 360.0, s / 100.0, v / 100.0)
    return Color(round(r * 255), round(g * 255), round(b * 255))

def color(r,g,b):
    return Color(min(max(round(r),0),255),min(max(round(g),0),255),min(max(round(b),0),255))

def noise(x,y,z):
    return (pnoise3(x, y, z,
            octaves=4, persistence=0.5, lacunarity=2.0, base=0)+1)/2