import subprocess,os
os.chdir(os.path.dirname(os.path.abspath(__file__))+'/build')
I='/home/claude/boomsquadsocialmedia/music/instrumentals/hero-spark-instrumental.mp3'
def dur(f): return float(subprocess.run(['ffprobe','-v','error','-show_entries','format=duration','-of','csv=p=0',f],capture_output=True,text=True).stdout)
parts=['v_open.mp4']+[f'v_seg{i}.mov' for i in range(1,7)]+['v_end.mp4']
args=[]
for p in parts: args+=['-i',p]
args+=['-ss','40','-t','2.0','-i',I,'-ss','60','-t','3.6','-i',I]
n=len(parts); XF=0.2; fl=[]
fl.append(f'[{n}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.05,afade=t=out:st=1.85:d=0.15,volume=0.8[a0]')
fl.append(f'[{n+1}:a]aresample=48000,aformat=channel_layouts=stereo,afade=t=in:d=0.1,afade=t=out:st=2.6:d=1.0,volume=0.8[a{n-1}]')
for i in range(1,n-1): fl.append(f'[{i}:a]aresample=48000,aformat=channel_layouts=stereo[a{i}]')
for i in range(n): fl.append(f'[{i}:v]fps=30,format=yuv420p,setsar=1,settb=1/30[v{i}]')
cv='v0'; ca='a0'; acc=dur(parts[0])
for i in range(1,n):
    off=acc-XF
    fl.append(f'[{cv}][v{i}]xfade=transition=slideup:duration={XF}:offset={off:.3f}[vx{i}]')
    fl.append(f'[{ca}][a{i}]acrossfade=d={XF}[ax{i}]')
    cv=f'vx{i}'; ca=f'ax{i}'; acc=off+dur(parts[i])
fl.append(f'[{ca}]loudnorm=I=-14:TP=-1.5:LRA=11[aout]')
subprocess.run(['ffmpeg','-v','error','-y']+args+['-filter_complex',';'.join(fl),'-map',f'[{cv}]','-map','[aout]','-c:v','libx264','-preset','veryfast','-crf','18','-pix_fmt','yuv420p','-r','30','-c:a','aac','-b:a','192k','-ar','48000','-movflags','+faststart','medley.mp4'],check=True)
print(acc)
