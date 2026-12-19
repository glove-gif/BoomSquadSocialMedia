import json, numpy as np, librosa, scipy.signal as ss, sys
M='/home/claude/boomsquadsocialmedia/music/album-power-power-up/'
P=json.load(open('pplan.json'))
for k in sys.argv[1:]:
    y,sr=librosa.load(M+P[k]['file'],sr=22050,mono=False)
    mid=(y[0]+y[1])/2-0.6*(y[0]-y[1])/2
    b,a=ss.butter(4,[300/(sr/2),3400/(sr/2)],'band'); v=ss.filtfilt(b,a,mid)
    on=librosa.onset.onset_detect(y=v,sr=sr,units='time',backtrack=False)
    L=json.load(open(f'ly/{k}.json'))['lines']
    idx=np.linspace(0,len(L)-1,8).astype(int)
    out=[]
    for i in idx:
        st=L[i]['start']; d=on[np.argmin(abs(on-st))]-st; out.append((round(st,2),round(d,2)))
    print(k, 'line-start vs nearest vocal-band onset (s):', out, 'max|d|', max(abs(x[1]) for x in out))
