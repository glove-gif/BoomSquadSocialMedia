import numpy as np, subprocess
SR=48000; DUR=20.0; N=int(SR*DUR); B=0.6244
def load(path, start=0, dur=None):
    cmd=["ffmpeg","-v","error","-ss",str(start),"-i",path]+(["-t",str(dur)] if dur else [])+["-f","f32le","-ac","2","-ar",str(SR),"-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
mus=load("/home/claude/boomsquadsocialmedia/music/album-power-power-up/03-Squad-Groove.mp3",116.309,DUR)
out=np.zeros((N,2),np.float32); out[:len(mus)]+=mus[:N]*0.42
# fade last 0.35 s for the loop
f=int(0.35*SR); out[N-f:]*=np.linspace(1,0.25,f)[:,None]
rng=np.random.default_rng(1)
def add(sig,t,g=1.0):
    i=int(t*SR); s=sig[:max(0,N-i)]; out[i:i+len(s)]+=s[:,None]*g if s.ndim==1 else s*g
def thump(d=0.35,f0=70):
    t=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f0*t*(1-0.4*t))*np.exp(-t*12)+rng.normal(0,1,len(t))*np.exp(-t*40)*0.5).astype(np.float32)
def whoosh(d=0.4):
    n=int(d*SR); x=rng.normal(0,1,n); k=np.convolve(x,np.ones(30)/30,'same'); env=np.sin(np.linspace(0,np.pi,n))**2; return (k*env*0.9).astype(np.float32)
def ding(f=1760,d=0.6):
    t=np.arange(int(d*SR))/SR; return ((np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.5*t))*np.exp(-t*6)*0.35).astype(np.float32)
add(whoosh(),0.0,0.6); add(thump(),1*B,1.0); add(whoosh(),1*B+0.31,0.4)
for k in (8,9,10): add(ding(1320),k*B,0.5); add(thump(0.2,110),k*B,0.4)
add(whoosh(0.5),12*B,0.6); add(thump(0.3,90),14*B,0.9)
add(whoosh(),17.5*B,0.5); add(thump(0.5,50),18*B,1.1)
add(thump(0.25,120),21*B,0.8); add(ding(2093,1.0),21*B,0.6)
add(ding(1760,0.8),18.0,0.4)
out.astype(np.float32).tofile("/tmp/r2/mix.f32")
