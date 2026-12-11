from rpi_ws281x import PixelStrip, Color, ws



def candy_cane_frag(x,y,frameCount):
    val = (((x+y)*10.0)+0.05*frameCount)%1
    if val>.25:
        return Color(255,255,255)
    return Color(255,0,0)



shaders = {
    "candy_cane":candy_cane_frag
}