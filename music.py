import numpy as np,wave
sr=48000;D=48.5;n=int(sr*D);b=60/72;rng=np.random.default_rng(4)
dry=np.zeros((n,2));pad=np.zeros((n,2))
hz=lambda m:440*2**((m-69)/12)
def note(t,m,v,pan=.5,L=5):
    i=max(0,int(t*sr)); k=min(int(L*sr),n-i)
    if k<=0:return
    x=np.arange(k)/sr;f=hz(m);s=0
    for h in range(1,8):
        fh=f*h*np.sqrt(1+.0003*h*h)
        if fh<9000:s=s+np.sin(2*np.pi*fh*x)*np.exp(-x*(.7+.55*h)*(f/260)**.4)/h**1.7
    s*=np.minimum(x/.006,1)*np.minimum((k/sr-x)/.1,1)*v
    dry[i:i+k,0]+=s*np.sqrt(1-pan);dry[i:i+k,1]+=s*np.sqrt(pan)
def padn(t,m,L,v):
    i=int(max(t,0)*sr);k=min(int(L*sr),n-i)
    if k<=0:return
    x=np.arange(k)/sr;e=np.clip(np.minimum(x/1.3,(k/sr-x)/1.3),0,1);e=e*e*(3-2*e)
    for c in(0,1):
        for dt in(-.12,.1):pad[i:i+k,c]+=v*e*(np.sin(2*np.pi*(hz(m)+dt*(1+c))*x+c)+.25*np.sin(4*np.pi*hz(m)*x))
CH=[(38,[57,62,65,69]),(34,[53,58,62,69]),(41,[57,60,65,72]),(36,[55,60,64,67])]
ME=[[(0,77),(2,76),(3,74)],[(0,74),(2.5,72)],[(0,72),(1.5,69),(3,72)],[(0,76),(2,72)]]
bars=13
for k in range(bars):
    r,c=CH[k%4];t=k*4*b
    note(t,r,.5,.45,6);note(t,r+12,.28,.5,5)
    for q,m in enumerate([c[0],c[1],c[2],c[3],c[2],c[1],c[2],c[1]]):
        note(t+q*b/2+rng.normal(0,.006),m,(.2 if k else .13)+rng.uniform(0,.05),.3+.05*q)
    if k>=2:
        for q,m in ME[k%4]:note(t+q*b,m,.3,.62)
    for m in c[:3]:padn(t-.6,m,4*b+1.6,.028 if k<4 else .04)
ir=rng.normal(size=(int(2.8*sr),2));x=np.arange(len(ir))/sr
ir*=(np.exp(-x*2.3))[:,None]
ir=np.stack([np.convolve(ir[:,c],np.ones(14)/14,'same') for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
N=1<<int(np.ceil(np.log2(n+len(ir))))
mix=dry+pad;wet=np.stack([np.fft.irfft(np.fft.rfft(mix[:,c],N)*np.fft.rfft(ir[:,c],N),N)[:n] for c in(0,1)],1)
o=mix+.38*wet;o/=np.abs(o).max()/.8
w=wave.open('music.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32767).astype('<i2').tobytes())
