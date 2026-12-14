import sys; sys.path.insert(0,'/tmp/claude-0/lv')
from engine import *
W,H=1280,720
cv=Canvas(W,H)
im=cv.background(((255,175,40),(220,50,20),(255,235,110)),0.7,'rays',0)
bc=sprite("dance-blastcaptain-bsb-0.png",640); paste_bottom(im,bc,1010,715)
lg=logo(330); paste_c(im,lg,205,100)
t1=text_img("POWER",170,YEL); paste_c(im,t1,410,300)
t2=text_img("POWER UP!",150,WHITE); paste_c(im,t2,430,450)
tag=text_img("LYRIC VIDEO",64,WHITE,fname="LuckiestGuy.ttf")
pill=Image.new("RGBA",(tag.width+30,tag.height+6),(0,0,0,0)); ImageDraw.Draw(pill).rounded_rectangle((0,8,pill.width-1,pill.height-8),radius=30,fill=(26,20,70,235))
pill.alpha_composite(tag,(15,3)); paste_c(im,pill,400,600)
im.convert("RGB").save("out/thumb.jpg",quality=92)
