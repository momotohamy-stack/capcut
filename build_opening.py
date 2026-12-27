"""python3 build_opening.py -> output/treasures_opening_night.mp4 (visitors on opening night, no text)"""
import subprocess,glob,os,sys
from concurrent.futures import ThreadPoolExecutor
for d in ('work','output'):os.makedirs(d,exist_ok=True)
b=60/96;X=.4
# clip, start, beats on screen
P=[('6196',2.9,6),('6192',0,5),('6185',2,4),('6175',5.5,5),('6171',.8,4),('6186',4.5,4),('6211',.5,4),('6184',2,4),('6176',.2,5),('6174',4,4),('6167',1.4,4),('6177',.2,5),('6173',5.6,4),('6197',22.6,4),('6169',1.4,4),('6172',3.2,3),('6211',19.8,4),('6213',.2,5),('6188',.8,8)]
T=sum(p[2] for p in P)*b+X
def run(c):subprocess.run(['ffmpeg','-v','error','-y']+c,check=True)
def prep(p):
    c,s,n=p[:3];out=f'work/{c}_{s}_{n:.2f}.mp4'
    if not os.path.exists(out):
        subprocess.run([sys.executable,'stabilize.py',glob.glob(f'clips/*{c}.mp4')[0],str(s),str(n*b+X+.1),out+'.tmp.mp4',*(map(str,p[3]) if len(p)>3 else [])],check=True)
        os.rename(out+'.tmp.mp4',out)
    return out
with ThreadPoolExecutor(3) as ex:fs=list(ex.map(prep,P))
a=[]
for f in fs:a+=['-i',f]
a+=['-i','music_opening.wav']
k=len(fs);g=''.join(f'[{i}:v]fps=30,settb=1/30,format=yuv420p[v{i}];' for i in range(k));t=0;p='v0'
for i in range(1,k):
    t+=P[i-1][2]*b;g+=f'[{p}][v{i}]xfade=transition=fade:duration={X}:offset={t:.4f}[x{i}];';p=f'x{i}'
g+=f'[{p}]fade=in:d=0.4,fade=out:st={T-.8}:d=0.8,format=yuv420p[v];[{k}:a]atrim=0:{T},afade=out:st={T-2}:d=2,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]'
out='output/treasures_opening_night.mp4'
run(a+['-filter_complex',g,'-map','[v]','-map','[a]','-t',str(T),'-c:v','libx264','-crf','20','-preset','fast','-maxrate','8M','-bufsize','16M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',out])
print(out,T)
