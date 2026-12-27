"""python3 build.py            -> output/treasures_reel.mp4 (title + end card)
python3 build.py --no-text  -> output/treasures_reel_no_text.mp4 (footage only, same length)"""
import subprocess,glob,os,sys
from concurrent.futures import ThreadPoolExecutor
for d in ('work','output'):os.makedirs(d,exist_ok=True)
NT='--no-text' in sys.argv
b=60/72;X=.5;E=5.2;T=51*b+E
# clip, start, beats on screen[, crop]
if NT:
    # crop keeps the printed invitations on the table out of frame
    P=[('6141',.8,7),('6147',.3,4),('6143',11.5,3),('6148',.5,5),('6148',6.5,3),('6145',5,4),('6142',3.3,3),('6144',1.5,3),('6146',1,3),('6147',3.9,3),('6143',19.5,3),('6146',13.2,3),('6145',9.2,3),('6149',8.6,2,(200,0,1.51)),('6144',9.5,4)]
    P.append(('6141',6.75,(T-X)/b-sum(p[2] for p in P)))
else:
    P=[('6141',.8,7),('6147',.3,4),('6143',11.5,3),('6148',.5,5),('6148',6.5,3),('6145',5,4),('6142',3.3,3),('6144',1.5,3),('6146',1,3),('6143',19.5,3),('6146',13.2,3),('6144',9.5,4),('6149',7.6,3),('6149',1.0,3)]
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
if not NT:a+=['-loop','1','-framerate','30','-t',str(E),'-i','end.png','-loop','1','-framerate','30','-t','6','-i','title.png']
a+=['-i','music.wav']
k=len(fs)+(not NT);g=''.join(f'[{i}:v]fps=30,settb=1/30,format=yuv420p[v{i}];' for i in range(k));t=0;p='v0'
for i in range(1,k):
    t+=P[i-1][2]*b;g+=f'[{p}][v{i}]xfade=transition=fade:duration={X}:offset={t:.4f}[x{i}];';p=f'x{i}'
if not NT:
    g+=f'[{k}:v]format=rgba,fade=in:st=0.5:d=0.8:alpha=1,fade=out:st=4.5:d=0.8:alpha=1[ti];[{p}][ti]overlay=eof_action=pass[o];';p='o'
m=k if NT else k+1
g+=f'[{p}]fade=in:d=0.4,fade=out:st={T-.7}:d=0.7,format=yuv420p[v];[{m}:a]atrim=0:{T},afade=in:d=0.3,afade=out:st={T-3}:d=3,loudnorm=I=-15:TP=-1.5:LRA=11,aresample=48000[a]'
out='output/treasures_reel_no_text.mp4' if NT else 'output/treasures_reel.mp4'
run(a+['-filter_complex',g,'-map','[v]','-map','[a]','-t',str(T),'-c:v','libx264','-crf','20','-preset','fast','-maxrate','8M','-bufsize','16M','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-movflags','+faststart',out])
print(out,T)
