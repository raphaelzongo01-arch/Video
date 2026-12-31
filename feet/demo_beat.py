"""Rythme provisoire ORIGINAL (pas la chanson) + partition, pour tester l'univers « macarena » avant d'avoir le vrai son."""
import json,os,numpy as np
import music as m
from scipy.io import wavfile
SR=m.SR;sp=60/104;LEAD=1.75;FZ=(24,3)  # freeze : au temps 24, dure 3 temps
def T(b): return LEAD+(b+(FZ[1] if b>=FZ[0] else 0))*sp   # temps musical -> secondes
END=40;DUR=T(END)+3.2;M=m.Mix(DUR)
K,C,H,HO=m.kick(),m.clap(),m.hat(),m.hat(True)
prog=[(45,(57,60,64)),(41,(57,60,65)),(48,(55,60,64)),(43,(55,59,62))]   # Am F C G
riff=[(0,76),(.75,74),(1.5,72),(2,69),(2.75,72),(3.5,74)]
nt=[];pad=[]
for bar in range(10):
    r,ch=prog[bar%4];b0=bar*4;drop=b0>=8
    if b0>=END: break
    for q in ch: pad.append((T(b0),3.9*sp,q,70))
    for o,q in riff:
        if b0+o<END: nt.append((T(b0+o),.45*sp,min(ch,key=lambda c:abs((c%12)-(q%12)))%12+72 if o in(0,2) else q,100))
    for o in ((0,1.5,2.5,3.5) if drop else (0,)): M.add('bass',T(b0+o),m.sub(r-12 if r>=45 else r,.8*sp,2.4,True),.45)
    for k in range(4):
        t=T(b0+k); M.add('drums',t,K,.85 if drop else .5)
        if k%2: M.add('drums',t,C,.55 if drop else .3)
        if drop:
            M.add('drums',t+.75*sp,K,.4); M.add('hats',t+.5*sp,HO,.16)
            for j in range(4): M.add('hats',t+j*sp/4,H,.1)
# riser vers le drop, tic-tac du freeze, impact
rng=np.random.default_rng(1)
def riser(te,d,g):
    n=int(d*SR);u=np.arange(n)/n;M.add('fx',te-d,m.filt(rng.normal(0,1,n),[700,9000],'band')*u**2.5*g)
def boom(t,g): n=int(1.4*SR);u=np.arange(n)/SR;M.add('fx',t,np.sin(2*np.pi*np.cumsum(38+80*np.exp(-u*9))/SR)*np.exp(-u*3)*g)
riser(T(8),2,.3);boom(T(8),.8);boom(T(END),.9)
f0=LEAD+FZ[0]*sp;n=int(.9*SR);u=np.arange(n)/SR;M.add('fx',f0,sum(np.sin(2*np.pi*f*u) for f in(2093,2637,3520))*np.exp(-u*6)*.12)
for k in range(1,FZ[1]): M.add('fx',f0+k*sp,np.sin(2*np.pi*1200*u)*np.exp(-u*60)*.3)
boom(T(FZ[0]),.8)
for prg,x,g in((12,nt,1.5),(4,pad,.8),(26,[(a+sp*.5,b*.2,c,60) for a,b,c,d in pad],.9)):
    y=m.midi(x,prg,m.B+'/_demo');b=M.bus('mel');k=min(len(y),M.n);b[:k]+=y[:k]*g
out=M.bus('mel')*1.5+M.bus('bass')*.7+M.bus('drums')*.7+M.bus('hats')*.6+M.bus('fx')
fin=np.zeros(M.n)
for i,q in enumerate((57,60,64,69,72,76)): M.add('end',T(END)+i*.03,m.cowbell(q,.05)*0)
# taps
N=[];s=0
def tap(b,l=None,d=0):
    global s
    if l is None: l=s; s^=1
    N.append(dict(t=round(T(b),4),l=l,d=round(d*sp,4),b=b))
for b in range(0,8): tap(b)
for b in(8,9,10): tap(b)
tap(11,-1)
tap(12,0,3);tap(13,1);tap(14,1);tap(15,1);tap(16,1,3);tap(17,0);tap(18,0);tap(19,0)
for b in(20,20.5,21,21.5,22): tap(b)
tap(23,-1);tap(24,-1)
s=0
for b in np.arange(25,31,.5): tap(float(b))
tap(31,-1);tap(32,0,2);tap(32.5,1);tap(33,1);tap(33.5,1);tap(34.5,1,1.5);tap(35,0);tap(35.5,0)
for b in(36.5,37,37.5): tap(b)
tap(38,-1);tap(39,-1);tap(40,-1)
N.sort(key=lambda a:a['t'])
n=int(.08*SR);u=np.arange(n)/SR
for a in N: M.add('tap',a['t'],np.sin(2*np.pi*230*u*(1+.5*np.exp(-u*60)))*np.exp(-u*55),.28)
out+=M.bus('tap');out=np.tanh(out/np.percentile(np.abs(out),99.6)*.95)*.75
q=int(1.2*SR);out[-q:]*=np.linspace(1,0,q)[:,None]
wavfile.write(m.B+'/macarena.wav',SR,(out*32767).astype(np.int16))
W=2048;ed=np.geomspace(45,11000,17);fr=np.fft.rfftfreq(W,1/SR);mono=np.pad(out.mean(1),(W//2,W));nf=int(DUR*60)
sp_=np.array([[np.sqrt((a[(fr>=x)&(fr<max(y,x+22))]**2).mean()) for x,y in zip(ed,ed[1:])] for a in (np.abs(np.fft.rfft(mono[int(i*SR/60):int(i*SR/60)+W]*np.hanning(W))) for i in range(nf))])
sp_=np.clip(sp_/(np.percentile(sp_,97,axis=0)+1e-9),0,1.2)
for i in range(1,nf): sp_[i]=np.maximum(sp_[i],sp_[i-1]*.86)
json.dump(dict(name='macarena',title='MACARENA',artist='DAMSO',dur=DUR,lead=LEAD,spb=sp,freeze=[dict(b=FZ[0],n=FZ[1])],drop=8,endb=END,end=T(END),notes=N,spec=np.round(sp_,2).tolist()),open(m.B+'/macarena.json','w'))
print('durée',round(DUR,1),'taps',len(N),'rms',out.std().round(3))
