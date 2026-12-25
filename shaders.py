from math import atan2, sin

from rpi_ws281x import PixelStrip, Color, ws
from util import *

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
    n = pow(noise(x*2,y*2+frameCount*0.02,frameCount*0.01)+.2,2)
    yn = n+(y-1.1)
    yn+=max(0,y-.7)
    yn*=4

    return color((yn+.5)*255,(yn-0.3)*255,0)

def blue_fire_frag(x, y, frameCount):
    n = pow(noise(x*2,y*2+frameCount*0.02,frameCount*0.01)+.2,2)
    yn = n+(y-1.1)
    yn+=max(0,y-.7)
    yn*=4


    return color(0,(yn-0.3)*255,(yn+.5)*255)

def peppermint_frag(x, y, frameCount):
    angle = atan2(0 - y, 0.55 - x) + PI + frameCount / 90
    angle *= 10
    angle %= 2 * PI;
    if (pow(0.55 - x, 2) + pow(0 - y, 2) < 0.01):
        return Color(255, 0, 0)
    if (angle < 1.6):
        return Color(255, 0, 0)
    return Color(255, 255, 255)


def rainbow_rays_frag(x,y,frameCount):
    angle = atan2(0-y,0.5-x)+PI + frameCount/40
    angle*=3
    angle%=2*PI
    return hsv(angle*(180/PI),100,100)


def snow_frag(x, y, frameCount):
    n = pow(noise(x*7,y*7-frameCount/100,0)+.5,10)

    if n<.5:
        return color(0,0,0)
    return color(n*255,n*255,n*255)

def smooth_candy_cane_frag(x,y,frameCount):
    val = (sin(((x + y) * 10.0) + 0.1 * frameCount)+1)/2
    return color(255, 255*val, 255*val)

def lightning_frag(x,y,frameCount):
    val = 0.55 * (1 - y) + noise(x * 2, y * 5, frameCount / 10) * (y)
    d = 1 - pow(abs((x) - (val)), 0.2)
    d *= d + .6
    d *= d + .6
    d *= d + .6
    d *= d + .6
    d += d / 1.4
    if d > 0.7:
        d += 0.3
    return color((d - 0.9) * 255, (d - 0.2) * 255, d * 255)

def firefly_frag(x,y,frameCount) :
    fireIndex = ((x+y*222)*7727)%3169/3169
    v = max(sin(frameCount/200+fireIndex*2*PI)-0.95,0)*(1/(1-0.95))
    c = color(166*v, 255*v, 0)
    return c

shaders = {
    "candy_cane":candy_cane_frag,
    "rainbow_y":rainbow_y_frag,
    "rainbow_diag":rainbow_diag_frag,
    "fire":fire_frag,
    "blue_fire":blue_fire_frag,
    "peppermint":peppermint_frag,
    "rainbow_rays":rainbow_rays_frag,
    "snow":snow_frag,
    "smooth_candy_cane":smooth_candy_cane_frag,
    "lightning":lightning_frag,
    "firefly_frag":firefly_frag
}