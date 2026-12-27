import subprocess,glob
import os
for d in ('work','output'):os.makedirs(d,exist_ok=True)
b=60/72;X=.5
# clip, start, beats on screen
P=[('6141',.8,7),('6147',.3,4),('6143',11.5,3),('6148',.5,5),('6148',6.5,3),('6145',5,4),('6142',3.3,3),('6144',1.5,3),('6146',1,3),('6143',19.5,3),('6146',13.2,3),('6144',9.5,4),('6149',7.6,3),('6149',1.0,3)]
G="eq=brightness=0.02:contrast=1.07:saturation=1.05:gamma=1.13,colorbalance=rm=-.015:bm=.02:rh=-.01:bh=.02"
def run(c):subprocess.run(['ffmpeg','-v','error','-y']+c,check=True)
fs=[]
for i,(c,s,n) in enumerate(P):
    src=glob.glob(f'clips/*{c}.mp4')[0];L=n*b+X+.1
    run(['-ss',str(s),'-t',str(L),'-i',src,'-an','-vf','fps=30','-crf','10',f'work/r{i}.mp4'])
    run(['-i',f'work/r{i}.mp4','-vf',f'vidstabdetect=shakiness=5:result=work/t{i}.trf','-f','null','-'])
    run(['-i',f'work/r{i}.mp4','-vf',f'vidstabtransform=input=work/t{i}.trf:smoothing=14:maxshift=40:maxangle=0.03:optzoom=1:interpol=bicubic,scale=1080:1920:flags=lanczos,unsharp=5:5:0.4,{G},format=yuv420p,setsar=1','-c:v','libx264','-crf','12','-preset','fast',f'work/c{i}.mp4'])
    fs.append(f'work/c{i}.mp4')
a=[]
for f in fs:a+=['-i',f]
E=5.2
a+=['-loop','1','-framerate','30','-t',str(E),'-i','end.png','-loop','1','-framerate','30','-t','6','-i','title.png','-i','music.wav']
k=len(fs);g=''.join(f'[{i}:v]fps=30,settb=1/30,format=yuv420p[v{i}];' for i in range(k+1));t=0;p='v0'
for i in range(1,k+1):
    t+=P[i-1][2]*b;g+=f'[{p}][v{i}]xfade=transition=fade:duration={X}:offset={t:.4f}[x{i}];';p=f'x{i}'
T=t+E
g+=f'[{k+1}:v]format=rgba,fade=in:st=0.5:d=0.8:alpha=1,fade=out:st=4.5:d=0.8:alpha=1[ti];[{p}][ti]overlay=eof_action=pass,fade=in:d=0.4,fade=out:st={T-.7}:d=0.7,format=yuv420p[v];[{k+2}:a]atrim=0:{T},afade=in:d=0.3,afade=out:st={T-3}:d=3,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]'
run(a+['-filter_complex',g,'-map','[v]','-map','[a]','-t',str(T),'-c:v','libx264','-crf','18','-preset','medium','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart','output/treasures_reel.mp4'])
print(T)
