from PIL import Image,ImageDraw,ImageFont
import numpy as np
W,H=1080,1920; CR=(240,226,208)
def F(n,s,w):
    f=ImageFont.truetype(f'fonts/{n}.ttf',s); f.set_variation_by_axes([w]); return f
def T(d,y,t,f,c=CR,tr=0,x=W/2):
    L=sum(d.textlength(a,font=f)+tr for a in t)-tr; p=x-L/2
    if not tr: d.text((x,y),t,font=f,fill=c,anchor='ms'); return
    for a in t: d.text((p,y),a,font=f,fill=c,anchor='ls'); p+=d.textlength(a,font=f)+tr
a=np.zeros((H,W,4),np.uint8); y=np.arange(H)
a[...,0],a[...,1],a[...,2]=30,14,16
a[...,3]=(215*np.clip(1-np.abs(y-330)/520,0,1)**.8)[:,None]
im=Image.fromarray(a); d=ImageDraw.Draw(im)
T(d,250,'ODYSSEY ART GALLERY',F('mo',30,500),tr=9)
T(d,405,'TREASURES',F('pf',142,500),tr=3)
T(d,475,'a gift of art',F('mo',42,400))
im.save('title.png')
im=Image.new('RGB',(W,H),(84,40,46)); d=ImageDraw.Draw(im)
T(d,400,'ODYSSEY ART GALLERY',F('mo',30,500),tr=9)
T(d,560,'TREASURES',F('pf',142,500),tr=3)
T(d,632,'a gift of art',F('mo',42,400))
N=[['Adham Shaker','Ahmed Hegazy','Ahmed Ramzy','Bishoy Mamdouh','Eman Elbaz','Engy Mohamed','Fathy Ali','Galal Gomaa'],['Hanan Abdullah','Hany Azzam','Hassan Ghanem','Heba Helmy','Mervat Shazly','Nabila Khawas','Nevine Galal','Nevine Nagy'],['Reda Khalil','Reem Shoukeir','Saber Taha','Saeed Badawy','Samir Abdel Ghani','Sherif Abdelkader','Tawfik Helal','Wagih Yassa']]
for i,c in enumerate(N):
    for j,n in enumerate(c): T(d,780+j*52,n,F('mo',29,500),x=215+i*325)
d.line((240,1220,840,1220),fill=CR,width=2)
T(d,1325,'27 DEC – 10 JAN',F('pf',74,500))
T(d,1400,'8 Elsheikh Almarsafi, Zamalek',F('mo',38,500))
T(d,1490,'ART CURATOR  NAGWA MAHDY',F('mo',25,500),tr=4)
im.save('end.png')
