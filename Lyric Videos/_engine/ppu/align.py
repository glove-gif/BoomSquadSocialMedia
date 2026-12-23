import json, re, sys
ALIAS={'bebot':{'beep','bebop','bebob','bot','bbot'},'baboms':{'babons','babon'},'sun':{'son'},'risen':{'risn'},'100':{'100'},'baboom':{'baboom','bye','baboons','baboon','baboms','bababoom','bbom'},'gavels':{'gambles','gables','gable'},'bebots':{'bebots'},'board':{'boy'},'gavel':{'gabble','scabble','gable','gamble'}}
def norm(w):
    w=w.lower().replace("'","").replace('’','')
    w=re.sub(r'[^a-z0-9]','',w)
    w=re.sub(r'(.)\1+',r'\1',w)  # collapse repeats
    return w
def eq(a,b):
    if a==b: return True
    if a in ALIAS and b in ALIAS[a]: return True
    if re.fullmatch(r'(fa|la)(la)*',a) and re.fullmatch(r'(fa|la)(la)*',b) and a[:2]==b[:2]: return True
    return False
def align(song):
    T=json.load(open(f'tr/{song}.json'))['words']; T=[t for t in T if t['type']=='word']
    tn=[norm(t['text']) for t in T]
    lines=[]; cur=0; problems=[]
    for raw in open(f'ly/{song}.txt'):
        raw=raw.strip()
        if not raw: continue
        if raw.startswith('@'):
            ts=float(raw[1:]); cur=next(i for i,t in enumerate(T) if t['start']>=ts); continue
        disp=raw.split(); words=[]
        k=0
        while k<len(disp):
            d=norm(disp[k]); hit=None
            for j in range(cur,min(cur+8,len(T))):
                if eq(d,tn[j]): hit=(j,1,None);break
                if k+1<len(disp) and d+norm(disp[k+1])==tn[j]: hit=(j,2,None);break
                if j+1<len(T) and d==tn[j]+tn[j+1]: hit=(j,1,j+1);break
            if hit is None:
                words.append({'w':disp[k],'start':None,'end':None}); problems.append((raw,disp[k])); k+=1; continue
            j,n,j2=hit; s,e=T[j]['start'],T[j2 if j2 else j]['end']
            if n==2:
                m=(s+e)/2; words.append({'w':disp[k],'start':s,'end':m}); words.append({'w':disp[k+1],'start':m,'end':e})
            else: words.append({'w':disp[k],'start':s,'end':e})
            cur=(j2 or j)+1; k+=n
        # interpolate missing
        for i,w in enumerate(words):
            if w['start'] is None:
                p=next((words[x]['end'] for x in range(i-1,-1,-1) if words[x]['end'] is not None),None)
                n_=next((words[x]['start'] for x in range(i+1,len(words)) if words[x]['start'] is not None),None)
                if p is None: p=n_-0.3
                if n_ is None: n_=p+0.3
                w['start']=p; w['end']=n_; w['interp']=True
        # fix zero/short durations
        for w in words:
            if w['end']-w['start']<0.12: w['end']=w['start']+0.12
        lines.append({'text':raw,'start':words[0]['start'],'end':words[-1]['end'],'words':words})
    return lines,problems
if __name__=='__main__':
    for s in sys.argv[1:]:
        L,P=align(s); json.dump({'lines':L},open(f'ly/{s}.json','w'),indent=1)
        print(s,len(L),'lines; unmatched:',P)
        for l in L: print(f"  {l['start']:7.2f}-{l['end']:7.2f} {l['text']}")
