import numpy as np, subprocess
SR=48000; DUR=20.0; N=int(SR*DUR); B=0.534
def load(path, start=0, dur=None):
    cmd=["ffmpeg","-v","error","-ss",str(start),"-i",path]+(["-t",str(dur)] if dur else [])+["-f","f32le","-ac","2","-ar",str(SR),"-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
mus=load("/home/claude/boomsquadsocialmedia/music/album-power-power-up/02-Hero-Bounce.mp3",51.223,DUR)
out=np.zeros((N,2),np.float32); out[:len(mus)]+=mus[:N]*0.42
f=int(0.35*SR); out[N-f:]*=np.linspace(1,0.3,f)[:,None]
rng=np.random.default_rng(8)
def add(sig,t,g=1.0):
    i=int(t*SR); s=sig[:max(0,N-i)]; out[i:i+len(s)]+=s[:,None]*g*0.45
def thump(d=0.35,f0=70):
    t=np.arange(int(d*SR))/SR; return (np.sin(2*np.pi*f0*t*(1-0.4*t))*np.exp(-t*12)+rng.normal(0,1,len(t))*np.exp(-t*40)*0.5).astype(np.float32)
def whoosh(d=0.4):
    n=int(d*SR); x=rng.normal(0,1,n); k=np.convolve(x,np.ones(30)/30,'same'); env=np.sin(np.linspace(0,np.pi,n))**2; return (k*env*0.9).astype(np.float32)
def ding(f=1760,d=0.6):
    t=np.arange(int(d*SR))/SR; return ((np.sin(2*np.pi*f*t)+0.5*np.sin(2*np.pi*f*1.5*t))*np.exp(-t*6)*0.35).astype(np.float32)
def honk(d=0.35):
    t=np.arange(int(d*SR))/SR; env=np.minimum(1,t*40)*np.exp(-t*3)
    return ((np.sign(np.sin(2*np.pi*330*t))*0.5+np.sign(np.sin(2*np.pi*415*t))*0.5)*env*0.12).astype(np.float32)
add(honk(),0.05,0.8); add(whoosh(0.5),0.35,0.6); add(thump(),1.75*B,1.0)
add(whoosh(0.5),4*B+0.2,0.4); add(thump(0.45,55),6*B,0.9)
add(honk(0.25),9*B+0.4,0.6); add(whoosh(0.6),9*B+0.3,0.4)
add(whoosh(0.4),16*B-0.3,0.5); add(thump(0.3,95),16.5*B,0.9); add(thump(0.3,115),18*B,0.9)
add(ding(1568),19*B,0.6); add(thump(0.5,50),22*B,1.1); add(whoosh(),21.3*B,0.5)
add(ding(2093,1.0),24*B,0.45); add(ding(1760,0.8),18.0,0.4)
out.astype(np.float32).tofile("/tmp/r/mix.f32")
