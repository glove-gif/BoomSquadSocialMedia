import numpy as np, subprocess
SR=48000; DUR=20.0; N=int(SR*DUR); B=0.3422
def load(path, start=0, dur=None):
    cmd=["ffmpeg","-v","error","-ss",str(start),"-i",path]+(["-t",str(dur)] if dur else [])+["-f","f32le","-ac","2","-ar",str(SR),"-"]
    return np.frombuffer(subprocess.run(cmd,capture_output=True,check=True).stdout,np.float32).reshape(-1,2).copy()
mus=load("/home/claude/boomsquadsocialmedia/music/christmas-classics-vol-1/01-Joy-to-the-World.mp3",96.200,DUR)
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
add(whoosh(),0.0,0.6); add(thump(),2*B,1.0); add(whoosh(),3*B,0.4)
add(thump(0.4,55),9*B,0.9)
for k in (13,15,17): add(ding(1320),k*B,0.6); add(thump(0.2,110),k*B,0.4)
add(whoosh(0.5),20*B,0.6); add(thump(0.3,90),23*B,0.9); add(thump(0.3,60),26*B,0.7)
add(thump(0.5,50),32*B,1.1); add(whoosh(),31*B,0.5)
for k in (36,37,38,39): add(ding(1568+k*40,0.5),k*B,0.5)
add(ding(2093,1.0),40*B,0.7)
add(ding(1760,0.8),18.0,0.4)
# voices with music ducking (~-6 dB)
for path,t0 in (("/tmp/r/v_baboom.mp3",6.55),("/tmp/r/v_gavel.mp3",9.55)):
    v=load(path); i=int(t0*SR); n=min(len(v),N-i)
    duck=np.ones(N,np.float32); a=int(0.08*SR)
    duck[i:i+n]=0.5; duck[i-a:i]=np.linspace(1,0.5,a); duck[i+n:i+n+a]=np.linspace(0.5,1,a)
    out*=duck[:,None]; out[i:i+n]+=v[:n]*1.6
out.astype(np.float32).tofile("/tmp/r/mix.f32")
