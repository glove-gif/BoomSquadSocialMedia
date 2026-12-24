import sys, math
sys.path.insert(0,'/home/claude/boomsquadsocialmedia/bsb-sprite-refs/tools')
sys.argv=['x','/tmp/claude-0/-home-claude/d31ecbdc-b779-50cc-93fe-9d3e0d61584d/scratchpad/build']
import importlib.util
spec=importlib.util.spec_from_file_location('m','/tmp/claude-0/-home-claude/d31ecbdc-b779-50cc-93fe-9d3e0d61584d/scratchpad/medley.py'); m=importlib.util.module_from_spec(spec); spec.loader.exec_module(m)
from sprite_layer import load_character
from PIL import Image, ImageDraw
W,H=1000,1500
m.W,m.H=W,H
im=m.bg(0.7).convert('RGBA'); m.confetti(im,0.3)
def T(y,txt,fp,size,fill):
    f=m.fit(txt,fp,size,W-80); d=ImageDraw.Draw(im); m.stroke_text(d,(W/2,y),txt,f,fill,sw=max(4,size//10))
m.paste_scaled(im,m.LOGO,W/2,110,300,1.0)
T(270,'SING-ALONG SONGS',m.LG,104,(255,230,60))
T(380,'FOR KIDS!',m.LG,104,(255,255,255))
xc=m.card(m.XMAS,330); pc=m.card(m.PPU,330)
m.paste_scaled(im,xc,W/2-190,640,xc.width,1.0,rot=5)
m.paste_scaled(im,pc,W/2+190,640,pc.width,1.0,rot=-5)
bc=load_character('/tmp/claude-0/-home-claude/d31ecbdc-b779-50cc-93fe-9d3e0d61584d/scratchpad/dance-blastcaptain-bsb-0.png',height=420)
im.alpha_composite(bc,(int(W/2-bc.width/2),860))
d=ImageDraw.Draw(im)
f=m.font(m.FR,46); txt='"Hero spark, shine bright!"'
tw=f.getlength(txt)+70
d.rounded_rectangle([(W-tw)/2,1300,(W+tw)/2,1375],radius=36,fill=(30,20,70,235),outline=(255,230,60),width=5)
d.text((W/2,1338),txt,font=f,fill=(255,255,255),anchor='mm')
T(1440,'STREAM NOW!',m.LG,96,(60,230,100))
im.convert('RGB').save(sys.argv[1]+'/pin.jpg',quality=92)
print(bc.size)
