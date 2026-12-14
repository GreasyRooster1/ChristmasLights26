from rpi_ws281x import PixelStrip, Color, ws

from main import hsv


def candy_cane_frag(x,y,frameCount):
    val = (((x+y)*3.0)+0.05*frameCount)%1
    if val>.25:
        return Color(255,255,255)
    return Color(255,0,0)

def rainbow_y_frag(x,y,frameCount):
    val = (((x+y)*3.0)+0.05*frameCount)%1
    if val>.25:
        return Color(255,255,255)
    return Color(255,0,0)

def rainbow_diag_frag(x,y,frameCount):
    val = (((x+y)*3.0)+0.05*frameCount)%1
    return hsv(val*360,100,100)



shaders = {
    "candy_cane":candy_cane_frag,
    "rainbow_y":rainbow_y_frag
}