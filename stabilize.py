"""Stabilise + colour-correct one shot in a single resample.
python3 stabilize.py SRC START LENGTH OUT [crop_x crop_y crop_scale]"""
import cv2,numpy as np,subprocess,sys
cv2.setNumThreads(2)
SW,SH,W,H=720,1280,1080,1920
def read(src,s,L):
    global SW,SH
    q=subprocess.run(['ffprobe','-v','error','-select_streams','v:0','-show_entries','stream=width,height','-of','csv=p=0:s=x',src],stdout=subprocess.PIPE,check=True,text=True).stdout.split()[0].split('x')
    SW,SH=sorted(map(int,q[:2]))               # phone clips are always portrait
    c=['ffmpeg','-v','error','-ss',f'{s:.4f}','-t',f'{L:.4f}','-i',src,'-an','-vf','fps=30','-f','rawvideo','-pix_fmt','bgr24','-']
    return np.frombuffer(subprocess.run(c,stdout=subprocess.PIPE,check=True).stdout,np.uint8).reshape(-1,SH,SW,3)
def gauss(x,sg):
    r=int(3*sg);k=np.exp(-.5*(np.arange(-r,r+1)/sg)**2);k/=k.sum()
    x=x.reshape(len(x),-1)
    # odd reflection keeps the speed of a pan at the ends
    r=min(r,len(x)-1);k=k[len(k)//2-r:len(k)//2+r+1];k=k/k.sum()
    p=np.concatenate([2*x[0]-x[r:0:-1],x,2*x[-1]-x[-2:-r-2:-1]])
    return np.stack([np.convolve(p[:,j],k,'valid') for j in range(x.shape[1])],1)
def motion(F):
    """per-frame similarity steps, as (dx,dy,angle,log scale) about the frame centre"""
    o=[np.zeros(4)];g0=cv2.cvtColor(F[0],cv2.COLOR_BGR2GRAY);cx,cy=SW/2,SH/2
    for f in F[1:]:
        g=cv2.cvtColor(f,cv2.COLOR_BGR2GRAY);v=o[-1]*0
        p=cv2.goodFeaturesToTrack(g0,500,.005,14)
        if p is not None and len(p)>8:
            q,st,_=cv2.calcOpticalFlowPyrLK(g0,g,p,None,winSize=(25,25),maxLevel=4)
            r,sb,_=cv2.calcOpticalFlowPyrLK(g,g0,q,None,winSize=(25,25),maxLevel=4)
            ok=(st[:,0]==1)&(sb[:,0]==1)&(np.linalg.norm(p-r,axis=2)[:,0]<.7)
            if ok.sum()>8:
                M,_=cv2.estimateAffinePartial2D(p[ok]-[cx,cy],q[ok]-[cx,cy],ransacReprojThreshold=1.5,maxIters=4000,confidence=.999)
                if M is not None:v=np.array([M[0,2],M[1,2],np.arctan2(M[1,0],M[0,0]),.5*np.log(M[0,0]**2+M[1,0]**2)])
        o.append(v);g0=g
    return np.array(o)
def mat(d,z):
    """source->output matrix for a correction d with zoom z"""
    s=z*np.exp(d[3]);c,n=s*np.cos(d[2]),s*np.sin(d[2])
    return np.array([[c,-n,SW/2+z*d[0]-c*SW/2+n*SH/2],[n,c,SH/2+z*d[1]-n*SW/2-c*SH/2],[0,0,1]])
def fits(d,z):
    i=np.linalg.inv(mat(d,z));q=i@np.array([[0,SW,SW,0],[0,0,SH,SH],[1,1,1,1.]])
    return q[0].min()>=0 and q[0].max()<=SW and q[1].min()>=0 and q[1].max()<=SH
def correction(P,sg,z):
    d=gauss(P,sg)-P;s=np.ones(len(d))
    for i in range(len(d)):
        if not fits(d[i],z):
            a,b=0,1
            for _ in range(12):
                m=(a+b)/2
                if fits(d[i]*m,z):a=m
                else:b=m
            s[i]=a
    r=15;p=np.pad(s,r,mode='edge');s=np.array([p[i:i+2*r+1].min() for i in range(len(s))])
    s=np.minimum(gauss(s,5)[:,0],1)
    for i in range(len(d)):
        while s[i]>0 and not fits(d[i]*s[i],z):s[i]-=.01
    return d*np.maximum(s,0)[:,None],s
def wall(F):
    v=F[::10,::6,::6].reshape(-1,3).astype(float);mx,mn=v.max(1),v.min(1)
    k=(mx>120)&(mx<245)&((mx-mn)<.22*mx)
    if k.mean()<.12:k=(mx>120)&(mx<245)&((mx-mn)<.4*mx)   # warm-lit shot
    w=v[k];w=w[w.max(1)>np.percentile(w.max(1),40)]
    return np.median(w,0)
def shake(P):
    """frame-to-frame jitter in px: path minus its own slow trend"""
    q=P[:,:2]-gauss(P[:,:2],10);return float(np.sqrt((np.diff(q,axis=0)**2).sum(1).mean()))
def lut(F):
    w=wall(F);t=np.array([195.,200,203])   # b,g,r: neutral wall, a touch warm
    g=t/w;m=g.mean();g=np.clip(m,.95,1.28)*(1+(g/m-1)*.9)
    x=np.arange(256)[:,None]*g/255
    x=np.where(x>.8,.8+.2*np.tanh((x-.8)/.2),x)          # roll off lights
    x=np.clip(x,0,1);x=x+.22*(x*x*(3-2*x)-x)-.012*(1-x)**4
    return np.clip(x*255,0,255).round().astype(np.uint8),w
def main(src,s,L,out,crop=None):
    s,L=float(s),float(L);pre=min(s,1.2);A=read(src,s-pre,L+pre+1.2)
    P=np.cumsum(motion(A),0);n0=round(pre*30);n1=min(len(A),n0+int(np.ceil(L*30)))
    for z in (1.09,1.12,1.16):                 # least zoom that hides the shake
        d,k=correction(P,24,z)
        if k[n0:n1].min()>.9:break
    lt,w=lut(A[n0:n1])
    Q=np.diag([W/SW,H/SH,1.])
    if crop:
        cx,cy,cz=crop;Q=Q@np.array([[cz,0,-cx*cz],[0,cz,-cy*cz],[0,0,1]])
    e=subprocess.Popen(['ffmpeg','-v','error','-y','-f','rawvideo','-pix_fmt','bgr24','-s',f'{W}x{H}','-r','30','-i','-','-vf','unsharp=5:5:0.45,eq=saturation=1.08,scale=out_color_matrix=bt709:out_range=tv,format=yuv420p,setsar=1','-colorspace','bt709','-c:v','libx264','-crf','12','-preset','veryfast','-threads','2',out],stdin=subprocess.PIPE)
    for i in range(n0,n1):
        f=cv2.warpPerspective(A[i],Q@mat(d[i],z),(W,H),flags=cv2.INTER_CUBIC,borderMode=cv2.BORDER_REPLICATE)
        e.stdin.write(np.dstack([lt[:,c][f[:,:,c]] for c in range(3)]).tobytes())
    e.stdin.close();assert e.wait()==0
    print(out,'jitter %.2f -> %.2f'%(shake(P[n0:n1]),shake((P+d)[n0:n1])),'zoom',z,'min strength %.2f'%k[n0:n1].min(),'wall rgb',w[::-1].round(),'->',[int(lt[int(w[c]),c]) for c in(2,1,0)],flush=True)
if __name__=='__main__':
    main(*sys.argv[1:5],crop=[float(x) for x in sys.argv[5:8]] if len(sys.argv)>5 else None)
