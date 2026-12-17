import colorsys
from rpi_ws281x import PixelStrip, Color, ws


def hsv(h,s,v):
    r, g, b = colorsys.hsv_to_rgb(h / 360.0, s / 100.0, v / 100.0)
    return Color(round(r * 255), round(g * 255), round(b * 255))

def color(r,g,b):
    return Color(round(r),round(g),round(b))