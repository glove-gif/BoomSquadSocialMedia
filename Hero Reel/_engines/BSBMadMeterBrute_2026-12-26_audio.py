import numpy as np, subprocess
SR=48000; DUR=20.0; N=int(SR*DUR); B=0.418; S0=104.08
def load(path, start=0, dur=None):
    cmd=["ffmpeg","-v","error","-ss",str(start),"-i",path]+(["-t",str(dur)] if dur else [])+["-f","f32le","-ac","2","-ar",str(SR),"-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
mus=load("/home/claude/boomsquadsocialmedia/music/album-power-power-up/06-Power-Drop.mp3",S0,DUR)
out=np.zeros((N,2),np.float32); out[:len(mus)]+=mus[:N]*0.45
f=int(0.4*SR); out[N-f:]*=np.linspace(1,0.3,f)[:,None]
rng=np.random.default_rng(26)
def add(sig,t,g=1.0):
    i=int(t*SR); s=sig[:max(0,N-i)]; out[i:i+len(s)]+=s[:,None]*g
def thump(d=0.35,f0=70):
    t=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f0*t*(1-0.4*t))*np.exp(-t*12)+rng.normal(0,1,len(t))*np.exp(-t*40)*0.5).astype(np.float32)
def whoosh(d=0.4):
    n=int(d*SR); x=rng.normal(0,1,n); k=np.convolve(x,np.ones(30)/30,'same'); env=np.sin(np.linspace(0,np.pi,n))**2; return (k*env*0.9).astype(np.float32)
def sweep(f0,f1,d=0.35,g=0.3):
    t=np.arange(int(d*SR))/SR; ph=2*np.pi*np.cumsum(np.linspace(f0,f1,len(t)))/SR; return (np.sin(ph)*np.exp(-t*3)*g).astype(np.float32)
def breath(d=1.2,rise=True):
    n=int(d*SR); x=rng.normal(0,1,n); k=np.convolve(x,np.ones(80)/80,'same'); env=np.linspace(0,1,n) if rise else np.linspace(1,0,n); return (k*env*np.sin(np.linspace(0,np.pi,n))*1.4).astype(np.float32)
add(whoosh(),0.0,0.6)
for t,big in ((2*B,0),(10*B,0),(12*B,0),(14*B,1)):
    add(thump(0.5 if big else 0.32, 45 if big else 80), t, 1.2 if big else 0.8)
for t in (2*B+0.18,10*B+0.18,12*B+0.18): add(sweep(220,520),t,0.8)   # grow
add(whoosh(0.35),2.3,0.4); add(whoosh(0.35),3.8,0.4); add(whoosh(0.5),6.7,0.5)
add(breath(1.2,True),8.3,0.5); add(breath(1.3,False),9.6,0.5)
for k in (23,24,25,26): add(sweep(700,260,0.25,0.35),k*B,0.8)   # shrink
add(sweep(500,1400,0.18,0.4),30*B,1.0); add(thump(0.2,160),30*B,0.5)   # boop
add(whoosh(0.35),13.2,0.4)
out.astype(np.float32).tofile("/tmp/r/mix.f32")
