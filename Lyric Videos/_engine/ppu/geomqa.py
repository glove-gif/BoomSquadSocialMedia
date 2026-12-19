# Geometric QA every 0.5 s: lyrics inside safe area, no overlap with characters or cover.
import sys, math, prender, render as R
SAFE=(96,54,R.W-96,R.H-54)
def boxes(s, st):
    out=[]
    ly=s.ly; i=ly.active(st)
    if i is not None:
        l=ly.lines[i]; size,rows=l['size'],l['rows']; f=R.font("LuckiestGuy.ttf",size); sp=f.getlength(" ")+size*0.1; lh=size*1.18
        top=ly.cy-lh*(len(rows)-1)/2
        for ri,row in enumerate(rows):
            tw=sum(f.getlength(l['disp'][k]) for k in row)+sp*(len(row)-1)
            out.append(('lyric',(R.W/2-tw/2-12,top+ri*lh-size*0.62,R.W/2+tw/2+12,top+ri*lh+size*0.62)))
        nxt=ly.lines[i+1] if i+1<len(ly.lines) else None
        if nxt is not None and nxt['start']-st<5:
            ns=int(size*0.5); img=R.text_img(" ".join(nxt['disp']),ns,(230,236,255,255),stroke=max(3,ns//10))
            w=min(img.width,1060); cy=top+lh*(len(rows)-1)+size*1.05
            out.append(('next',(R.W/2-w/2,cy-img.height/2,R.W/2+w/2,cy+img.height/2)))
    return out
def charboxes(s, st):
    out=[]
    for t0,t1,names in s.events:
        if st<t0-0.1 or st>t1+0.6: continue
        for si,n in enumerate(names[:2]):
            sp=R.sprite(n,400); cx,by=R.SLOTS[si]
            out.append(('char',(cx-sp.width/2+24,by-sp.height+48-14,cx+sp.width/2-24,by)))
    return out
def ov(a,b): return not(a[2]<=b[0] or b[2]<=a[0] or a[3]<=b[1] or b[3]<=a[1])
bad=0
for k in sys.argv[1:]:
    s=R.Song(k); cov=('cover',(R.W-150-90,240-90,R.W-150+90,240+90)); n=0
    t=0.0
    while t<s.dur:
        L=boxes(s,t); C=charboxes(s,t)
        for nm,b in L:
            if b[0]<SAFE[0] or b[2]>SAFE[2] or b[1]<SAFE[1] or b[3]>SAFE[3]: print(k,t,'OUTSIDE SAFE',nm,[int(x) for x in b]); bad+=1
            for cn,cb in C+[cov]:
                if ov(b,cb): print(k,t,'OVERLAP',nm,cn,[int(x) for x in b],[int(x) for x in cb]); bad+=1
        for cn,cb in C:
            if cb[0]<40 or cb[2]>R.W-40: print(k,t,'char near edge',[int(x) for x in cb]); bad+=1
        t+=0.5; n+=1
    print(k,'checked',n,'samples')
print('issues',bad)
