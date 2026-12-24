import numpy as np, subprocess
SR=48000; DUR=20.0; N=int(SR*DUR); B=0.4086; S0=118.73
def load(path, start=0, dur=None):
    cmd=["ffmpeg","-v","error","-ss",str(start),"-i",path]+(["-t",str(dur)] if dur else [])+["-f","f32le","-ac","2","-ar",str(SR),"-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
mus=load("/home/claude/boomsquadsocialmedia/music/album-power-power-up/05-Rock-the-Squad.mp3",S0,DUR)
out=np.zeros((N,2),np.float32); out[:len(mus)]+=mus[:N]*0.45
f=int(0.4*SR); out[N-f:]*=np.linspace(1,0.3,f)[:,None]
rng=np.random.default_rng(5)
def add(sig,t,g=1.0):
    i=int(t*SR); s=sig[:max(0,N-i)]; out[i:i+len(s)]+=s[:,None]*g
def thump(d=0.35,f0=70):
    t=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f0*t*(1-0.4*t))*np.exp(-t*12)+rng.normal(0,1,len(t))*np.exp(-t*40)*0.5).astype(np.float32)
def whoosh(d=0.4):
    n=int(d*SR); x=rng.normal(0,1,n); k=np.convolve(x,np.ones(30)/30,'same'); env=np.sin(np.linspace(0,np.pi,n))**2; return (k*env*0.9).astype(np.float32)
def ding(f=1760,d=0.5):
    t=np.arange(int(d*SR))/SR; return ((np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.5*t))*np.exp(-t*7)*0.3).astype(np.float32)
def tick():
    t=np.arange(int(0.03*SR))/SR; return (np.sin(2*np.pi*2400*t)*np.exp(-t*150)*0.25).astype(np.float32)
hits=[2,4,12,14,15,16,17,19,20,23]
add(whoosh(),0.0,0.6)
for n,k in enumerate(hits):
    big = k in (2,23)
    add(thump(0.5 if big else 0.3, 50 if big else 85), k*B, 1.1 if big else 0.75)
    add(ding(1320+60*n,0.4), k*B+0.05, 0.35)
for k in (11,12.6,15.6,18.4): add(whoosh(0.35),k*B,0.4)
for s in np.arange(0.2,9.4,1.0): add(tick(),s,0.5)
add(ding(2093,0.9),9.5,0.5); add(ding(2637,0.9),9.62,0.4)
out.astype(np.float32).tofile("/tmp/r/mix.f32")
