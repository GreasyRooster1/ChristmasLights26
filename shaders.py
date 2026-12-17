from rpi_ws281x import PixelStrip, Color, ws
from perlin_noise import PerlinNoise
from util import *

noise = PerlinNoise(octaves=4, seed=42)

def candy_cane_frag(x,y,frameCount):
    val = (((x + y) * 2.0) + 0.02 * frameCount) % 1
    if val>.25:
        return Color(255,255,255)
    return Color(255,0,0)

def rainbow_y_frag(x,y,frameCount):
    val = (y*3.0 + 0.05 * frameCount) % 1
    return hsv(val * 360, 100, 100)

def rainbow_diag_frag(x,y,frameCount):
    val = (((x+y)*3.0)+0.05*frameCount)%1
    return hsv(val*360,100,100)

def fire_frag(x,y,frameCount):
    n = pow(noise([x*2,y*2+frameCount*0.02,frameCount*0.01])+.2,2)
    yn = n+(y-1.1)
    yn+=max(0,y-.7)
    yn*=4

    return color((yn+.5)*255,(yn-0.3)*255,0)

shaders = {
    "candy_cane":candy_cane_frag,
    "rainbow_y":rainbow_y_frag,
    "rainbow_diag":rainbow_diag_frag,
    "fire":fire_frag,
}