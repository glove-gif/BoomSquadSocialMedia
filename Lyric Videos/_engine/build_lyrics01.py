import json,re
W=json.load(open('w1.json'))['words']
W=[w for w in W if w['type']=='word']
# (section, text, start, end)
C=lambda a,b,c,d,e,f,g,h,i,j,k,l,m,n,o,p: None
L=[]
def add(sec,txt,s,e): L.append(dict(section=sec,text=txt,start=s,end=e))
add('intro',"It's time to power, power up!",8.9,12.4)
add('verse1',"In Mega Big City when trouble's in sight,",23.7,26.8)
add('verse1',"five brave heroes are ready to fight.",27.15,29.9)
add('verse1',"With a power-up glove and a heart that's true,",30.1,33.2)
add('verse1',"the Boom Squad is coming to rescue you!",33.55,36.7)
add('verse1',"Go, go, Boom Squad!",37.05,38.8)
add('verse1',"Go, go, Boom Squad!",40.35,42.1)
def chorus(sec,t,single_first=False):
    seq=[("Power, power up! Power, power up!",t[0],t[1]),("Heroes in the sky!",t[2],t[3]),
         ("Power, power up! Power, power up!",t[4],t[5]),("Watch the heroes fly!",t[6],t[7]),
         ("Brave and strong and kind,",t[8],t[9]),("made by God's design!",t[10],t[11]),
         ("Power, power up!",t[12],t[13]),("Boom Squad!",t[14],t[15])]
    if single_first: seq[0]=("Power, power up!",t[0],t[1])
    for x in seq: add(sec,*x)
chorus('chorus1',[45.3,48.1,48.4,50.6,51.9,54.7,55.0,57.0,58.25,61.0,61.6,64.2,65.05,67.0,67.5,68.9])
add('verse2',"Vylex has a plan and his No-Bots too,",71.4,74.3)
add('verse2',"but the Boom Squad knows just what to do.",74.5,77.55)
add('verse2',"With Blast Captain leading and BeBot on call,",77.65,81.25)
add('verse2',"together the Boom Squad will stand up tall!",81.3,84.45)
add('verse2',"Go, go, Boom Squad!",84.8,86.5)
add('verse2',"Go, go, Boom Squad!",88.05,89.8)
add('rollcall',"Buster, stick! Baboom, boomerang!",91.35,94.3)
add('rollcall',"Scout, shield! Gavel, hammer!",94.55,96.25)
add('rollcall',"Ratchet, hoverboard!",96.28,97.6)
add('rollcall',"Go, go, go, go, go, go, go, Boom Squad!",97.9,101.2)
add('rollcall',"Go, go, go, go, go, go, Boom Squad!",101.24,104.5)
chorus('chorus2',[117.6,118.8,120.7,122.2,124.15,127.0,127.25,129.55,130.5,133.2,133.75,136.45,137.25,139.35,141.3,142.5],single_first=True)
chorus('chorus3',[143.7,146.55,146.8,148.9,150.25,153.0,153.3,155.4,156.5,159.2,159.8,162.4,163.2,165.3,165.65,166.9])
add('outro',"Power, power up!",169.8,175.4)
add('outro',"Boom Squad!",175.42,176.7)
add('outro',"Power, power up!",185.1,186.3)
add('outro',"Boom Squad!",186.75,188.3)
tok=lambda s: re.findall(r"[A-Za-z][A-Za-z'\-]*",s)
norm=lambda s: re.sub(r"[^a-z]","",s.lower())
for l in L:
    toks=tok(l['text'])
    cand=[w for w in W if w['start']>=l['start']-0.08 and w['start']<=l['end']+0.02]
    cw=[]
    for w in cand: cw+= [w] if '-' not in w['text'] or norm(w['text']) in ('powerup','nobots') else [w]
    good = len(cand)==len(toks) and all(c['end']-c['start']>0.03 for c in cand)
    words=[]
    if good:
        for t,c in zip(toks,cand): words.append(dict(w=t,start=round(c['start'],2),end=round(max(c['end'],c['start']+0.12),2)))
        l['timing']='scribe'
    else:
        d=(l['end']-l['start'])/len(toks)
        for i,t in enumerate(toks): words.append(dict(w=t,start=round(l['start']+i*d,2),end=round(l['start']+(i+1)*d,2)))
        l['timing']='even'
    l['words']=words
json.dump(dict(song="Power Power Up!",artist="The Boom Squad",album="Power Power Up",lines=L),open('01-Power-Power-Up.json','w'),indent=1)
for l in L: print(l['timing'],l['section'],l['text'],len(tok(l['text'])))
