import numpy as np,wave
sr=48000;D=56;n=int(sr*D);b=60/96;rng=np.random.default_rng(7)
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
"""Lighter, faster piano piece (96 bpm) for the opening-night reel"""
hit=np.zeros((n,2))
def add(i,s,p=.5):
    k=min(len(s),n-i)
    if k>0:hit[i:i+k,0]+=s[:k]*np.sqrt(1-p);hit[i:i+k,1]+=s[:k]*np.sqrt(p)
x=np.arange(int(.35*sr))/sr
kick=np.sin(2*np.pi*(48*x+3.2*(1-np.exp(-x*32))))*np.exp(-x*11)*np.minimum(x/.004,1)
x=np.arange(int(.07*sr))/sr;ns=rng.normal(size=len(x));shk=np.diff(ns,prepend=0)*np.exp(-x*75)*np.minimum(x/.006,1)
CH=[(38,[57,62,66,69]),(35,[54,59,62,66]),(43,[55,59,62,67]),(45,[57,61,64,69])]
ME=[[(0,78),(1.5,76),(2.5,74)],[(0,73),(1,74),(2.5,78)],[(0,79),(1.5,78),(3,74)],[(0,76),(2,73),(3,74)]]
bars=21
for k in range(bars):
    r,c=CH[k%4];t=k*4*b;end=k==bars-1
    if end:r,c=CH[0]
    note(t,r,.45,.45,4);note(t,r+12,.22,.5,4)
    if end:
        for m in c+[74]:note(t,m,.3,.5,6)
        break
    if k>=2:note(t+2.5*b,r+12,.2,.45,2)
    for q,m in enumerate([0,2,1,3,2,1,3,2]):
        note(t+q*b/2+rng.normal(0,.005),c[m],(.24 if q%4==0 else .17)+rng.uniform(0,.04),.3+.05*q,3)
    if k>=2:
        for q,m in ME[k%4]:
            note(t+q*b,m,.3,.62,4)
            if k>=10:note(t+q*b,m+12,.11,.7,3)
    for m in c[:3]:padn(t-.5,m,4*b+1.3,.025 if k<4 else .036)
    if k>=4 and k<bars-2:
        for q in(0,2,3.5 if k%2 else 2):add(int((t+q*b)*sr),kick*.5)
    if k>=6 and k<bars-2:
        for q in range(8):add(int((t+q*b/2)*sr),shk*(.05 if q%2 else .025),.65)
ir=rng.normal(size=(int(2.8*sr),2));x=np.arange(len(ir))/sr
ir*=(np.exp(-x*2.3))[:,None]
ir=np.stack([np.convolve(ir[:,c],np.ones(14)/14,'same') for c in(0,1)],1);ir/=np.sqrt((ir**2).sum(0))
N=1<<int(np.ceil(np.log2(n+len(ir))))
mix=dry+pad;wet=np.stack([np.fft.irfft(np.fft.rfft(mix[:,c],N)*np.fft.rfft(ir[:,c],N),N)[:n] for c in(0,1)],1)
o=mix+.32*wet+hit;o/=np.abs(o).max()/.8
w=wave.open('music_opening.wav','wb');w.setnchannels(2);w.setsampwidth(2);w.setframerate(sr);w.writeframes((o*32767).astype('<i2').tobytes())
