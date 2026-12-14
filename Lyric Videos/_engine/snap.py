import sys, json
sys.argv=[sys.argv[0]]+sys.argv[1:]
import render01 as R
from engine import *
mode=sys.argv[1]; times=[float(x) for x in sys.argv[2].split(',')]; t1=float(sys.argv[3]) if len(sys.argv)>3 else R.SONG_END
R.END_T0=t1
L=R.LAYOUT[mode]; cv=Canvas(L['W'],L['H'])
lyr=LyricRenderer(json.loads(json.dumps(R.LY['lines'])),L['ly_size'],L['ly_maxw'],L['ly_cy'],L['next_gap']); lyr.frame_w=L['W']
import time
for t in times:
    a=time.time(); fr=R.render_frame(cv,L,mode,t,lyr); 
    fr.convert('RGB').save(f'/tmp/claude-0/lv/snap_{mode}_{t:.2f}.jpg',quality=85); print(t, round(time.time()-a,3))
