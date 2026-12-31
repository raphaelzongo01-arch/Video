"""Musique + partition de taps pour les vidéos « Tap with your FEET ».
Mélodies du domaine public, arrangements originaux. Sort build/<nom>.wav et build/<nom>.json
usage : python3 music.py cave|reef|candy|space|haunt|ice
"""
import sys, json, subprocess, struct, os
import numpy as np
from scipy.signal import butter, sosfilt, fftconvolve
from scipy.io import wavfile
SR=44100
HERE=os.path.dirname(os.path.abspath(__file__)); B=os.path.join(HERE,'build'); os.makedirs(B,exist_ok=True)
SF='/usr/share/sounds/sf2/FluidR3_GM.sf2'
NN={'C':0,'D':2,'E':4,'F':5,'G':7,'A':9,'B':11}
def p(s):
    if s=='r': return None
    n=NN[s[0]]; i=1
    while s[i] in '#b': n+= 1 if s[i]=='#' else -1; i+=1
    return n+12*(int(s[i:])+1)
def mel(txt):
    """'B3/.5 C#4 D4/1' : la durée est conservée tant qu'elle n'est pas redonnée"""
    out=[];d=.5;t=0
    for w in txt.split():
        if '/' in w: w,x=w.split('/'); d=float(x)
        q=p(w)
        if q is not None: out.append((t,q,d))
        t+=d
    return out,t
def ch(txt):
    """'Bm:4 F#:2' -> accords"""
    out=[];t=0
    for w in txt.split():
        n,d=w.split(':'); d=float(d); minor=n.endswith('m'); r=p(n.rstrip('m')+'2')
        out.append((t,r,minor,d)); t+=d
    return out
# ---------------------------------------------------------------- morceaux
MK_A="B3/.5 C#4 D4 E4 F#4 D4 F#4/1 F4/.5 C#4 F4/1 E4/.5 C4 E4/1 B3/.5 C#4 D4 E4 F#4 D4 F#4 B4 A4 F#4 D4 F#4 A4/2"
MK_B="F#4/.5 G#4 A#4 B4 C#5 A#4 C#5/1 D5/.5 A#4 D5/1 C#5/.5 A#4 C#5/1 F#4/.5 G#4 A#4 B4 C#5 A#4 C#5/1 D5/.5 A#4 D5/1 C#5/2"
CC_1="D5/2 E5/.5 G5 F#5 E5 A5/1 A5 A5/.5 B5 F#5 G5 E5/1 E5 E5/.5 G5 F#5 E5 D5 D6 C#6 B5 A5 G5 F#5 E5"
CC_2="D5/2 E5/.5 G5 F#5 E5 A5/1 A5 A5/.5 B5 F#5 G5 E5/1 E5 E5/.5 G5 F#5 E5 D5 A5 E5 F#5 D5/1 D5"
TM_A="C5/.5 r D5/.25 C5 B4 C5 E5/.5 r F5/.25 E5 D#5 E5 B5 A5 G#5 A5 B5 A5 G#5 A5 C6/1 A5/.5 C6 B5 A5 G5 A5 B5 A5 G5 A5 B5 A5 G5 F#5 E5/1 B4/.25 A4 G#4 A4"
TM_B="G5/.5 G5 A5/.25 G5 F5 E5 D5/1 E5/.5 F5 G5 G5 A5/.25 G5 F5 E5 D5/1 C5/.5 D5 E5 E5 F5/.25 E5 D5 C5 B4/1 C5/.5 D5 E5 E5 F5/.25 E5 D5 C5 B4/1 A5/.5 B5"
TM_C="C#6/1 A5/.5 B5 C#6 B5 A5 G#5 F#5 G#5 A5 B5 G#5 E5 A5 B5 C#6/1 A5/.5 B5 C#6 B5 A5 G#5 F#5 B5 G#5 E5 A5/1 A5/.5 B5"
WT="G4/.5 G4/.25 G4 G4/.5 G4/.25 G4 C5/.5 D5 E5 G4/.25 G4 G4/.5 G4/.25 G4 G4/.5 G4/.25 C5 E5/.5 D5 B4 G4/.25 G4 G4/.5 G4/.25 G4 G4/.5 G4/.25 G4 C5/.5 D5 E5 C5/.25 E5 G5/1.25 F5/.25 E5 D5 C5/.5 E5 C5 G4/.25 G4"
SW="F#5/2 B4/.5 C#5 D5 E5 F#5/1.5 D5/.5 F#5/1.5 D5/.5 F#5/1.5 B4/.5 D5 B4 G4 D5 B4/2 r/.5 E5 D5 C#5"
SW2="F#5/.5 F#5 F#5 F#5 B4 C#5 D5 E5 F#5 F#5 F#5 D5 F#5 F#5 F#5 D5 F#5 F#5 F#5 B4 D5 B4 G4 D5 B4 B4 B4 B4 r E5 D5 C#5"
CB_1=("Bb4/1 A4/.5 Bb4 G4/1 "*4).strip()
CB_2=("Bb5/1 A5/.5 Bb5 G5/1 "*4).strip()
CB_3="G5/1 G5/.5 G5 F5 Eb5 D5/1 D5/.5 D5 C5 Bb4 C5/1 C5/.5 C5 D5 C5 G4/1 Bb4/.5 A4 G4/1"
SONGS={
 'cave':dict(style='epic',beats=4,bpm=[126,140,155,170,188],lanes=2,
   ph={'A':(MK_A,'Bm:4 C#:2 C:2 Bm:4 D:4'),'B':(MK_B,'F#:4 D:2 F#:2 F#:4 D:2 F#:2')},
   lv=['AA','BB','AA','BB','AA'],tr=[0,0,0,0,0],oc=[0,0,1,1,1],
   lead=[[(45,1.),(70,.7)],[(45,.9),(48,.6),(70,.6)],[(48,.9),(45,.7)],[(48,.8),(61,.6)],[(48,.8),(61,.8),(56,.5)]]),
 'reef':dict(style='house',beats=4,bpm=[128,138,150,165,184],lanes=2,
   ph={'A':(CC_1,'D:4 A:4 A:4 D:2 A:2'),'B':(CC_2,'D:4 A:4 A:4 D:1 A:1 D:2')},
   lv=['AB','AB','AB','AB','AB'],tr=[0,0,0,2,4],oc=[-1,0,0,0,0],
   lead=[[(114,.9),(12,.8)],[(12,.7),(114,.6),(56,.4)],[(61,.7),(12,.6)],[(61,.8),(56,.6)],[(61,.8),(56,.7),(72,.5)]]),
 'candy':dict(style='pop',beats=4,bpm=[122,132,144,156,170],lanes=2,
   ph={'A':(TM_A,'Am:4 Am:2 Am:2 Em:2 Em:2 B:2 Em:2'),'B':(TM_B,'C:2 G:2 C:2 G:2 Am:2 E:2 Am:2 E:2'),'C':(TM_C,'A:4 D:2 E:2 A:4 D:1 E:1 A:2')},
   lv=['AA','BB','AC','BA','CC'],tr=[0,0,0,0,2],oc=[0,0,0,0,0],
   lead=[[(9,.6),(6,.9)],[(6,.8),(9,.5),(11,.5)],[(6,.7),(80,.25),(9,.5)],[(6,.7),(48,.4),(9,.5)],[(61,.6),(6,.6),(9,.6)]]),
 'space':dict(style='trance',beats=4,bpm=[128,140,152,166,182],lanes=3,
   ph={'A':(WT,'C:2 C:2 G:2 G:2 C:2 C:2 G:2 C:2')},
   lv=['AA']*5,tr=[0,0,2,2,4],oc=[0,0,0,0,1],
   lead=[[(81,.3),(60,.5)],[(56,.7),(81,.25)],[(56,.7),(81,.3)],[(61,.8),(56,.6)],[(61,.8),(56,.7),(81,.2)]]),
 'haunt':dict(style='phonk',beats=4,bpm=[124,134,146,158,172],lanes=2,
   ph={'A':(SW,'Bm:4 Bm:4 G:2 Em:2 Bm:2 F#:2'),'B':(SW2,'Bm:4 Bm:4 G:2 Em:2 Bm:2 F#:2')},
   lv=['AA','AB','BA','BB','BB'],tr=[0,0,0,2,3],oc=[0,0,0,0,0],
   lead=[[(10,.9),(68,.6)],[(10,.7),(48,.5)],[(48,.7),(52,.5)],[(48,.7),(52,.6)],[(48,.8),(61,.5),(52,.5)]]),
 'ice':dict(style='dnb',beats=3,bpm=[150,164,178,192,208],lanes=2,
   ph={'A':(CB_1,'Gm:3 F:3 Eb:3 D:3'),'B':(CB_2,'Gm:3 F:3 Eb:3 D:3'),'C':(CB_3,'Eb:3 Gm:3 Cm:3 Gm:3')},
   lv=['AAB','ABC','CCB','BCC','CBCB'],tr=[0,0,0,0,2],oc=[0,0,0,0,0],
   lead=[[(9,.8),(14,.35)],[(9,.7),(14,.3),(45,.6)],[(48,.6),(9,.7)],[(48,.8),(9,.6),(52,.4)],[(48,.8),(9,.7),(61,.6)]]),
}
NAMES=['EASY','HOLD IT','FASTER','CHAOS','INSANE']
# ---------------------------------------------------------------- outils audio
rng=np.random.default_rng(7)
def filt(x,f,kind,o=2): return sosfilt(butter(o,np.clip(np.array(f)/(SR/2),1e-4,.99),kind,output='sos'),x,axis=0)
def env(n,a,d,s=0,r=0):
    t=np.arange(n)/SR; e=np.minimum(t/max(a,1e-4),1)*(s+(1-s)*np.exp(-np.maximum(t-a,0)/d)); k=int(.004*SR)
    if n>2*k: e[-k:]*=np.linspace(1,0,k)
    return e
def hz(m): return 440*2**((m-69)/12)
def saw(f,n,ph=0):
    t=(np.arange(n)*f/SR+ph)%1; dt=f/SR; s=2*t-1
    a=t<dt; x=t[a]/dt; s[a]-=x+x-x*x-1
    a=t>1-dt; x=(t[a]-1)/dt; s[a]-=x*x+x+x+1
    return s
def supersaw(m,d,bright=5000,nv=5,dec=.35,sus=.25):
    n=int(d*SR); L=np.zeros(n);R=np.zeros(n)
    for i in range(nv):
        det=(i-(nv-1)/2)*.09; s=saw(hz(m+det),n,rng.random()); pan=i/(nv-1) if nv>1 else .5
        L+=s*(1-pan*.8);R+=s*(.2+pan*.8)
    x=np.stack([L,R],1)/nv; e=env(n,.004,dec,sus)
    return filt(x,bright,'low')*e[:,None]
def kick(k=1.):
    n=int(.34*SR);t=np.arange(n)/SR; f=48+150*np.exp(-t*38)
    x=np.sin(2*np.pi*np.cumsum(f)/SR)*np.exp(-t*9); x[:200]+=rng.normal(0,.35,200)*np.linspace(1,0,200)
    return np.tanh(x*1.9*k)
def clap():
    n=int(.22*SR);t=np.arange(n)/SR; e=sum(np.where(t>=o,np.exp(-(t-o)*(140 if o<.02 else 24)),0) for o in(0,.009,.018,.026))
    return filt(rng.normal(0,1,n)*e,[900,7000],'band')*.9
def snare():
    n=int(.2*SR);t=np.arange(n)/SR
    return np.tanh(filt(rng.normal(0,1,n),1500,'high')*np.exp(-t*22)*.7+np.sin(2*np.pi*(190+60*np.exp(-t*40))*t)*np.exp(-t*20)*.9)
def hat(o=False):
    n=int((.2 if o else .05)*SR);t=np.arange(n)/SR
    return filt(rng.normal(0,1,n),7500,'high',4)*np.exp(-t*(16 if o else 80))
def cowbell(m,d=.3):
    n=int(d*SR);t=np.arange(n)/SR;f=hz(m)
    x=np.sign(np.sin(2*np.pi*f*t))*.5+np.sign(np.sin(2*np.pi*f*1.4826*t))*.5
    return np.tanh(filt(x,[f*.8,min(f*6,15000)],'band')*2.2)*np.exp(-t*11)
def sub(m,d,drive=1.5,glide=False):
    n=int(d*SR);t=np.arange(n)/SR; f=np.full(n,hz(m)); 
    if glide: f*=1+.6*np.exp(-t*30)
    x=np.sin(2*np.pi*np.cumsum(f)/SR); return np.tanh(x*drive)*env(n,.004,d*1.2,.5)
class Mix:
    def __init__(s,T): s.b={}; s.n=int(T*SR)
    def bus(s,k): return s.b.setdefault(k,np.zeros((s.n,2)))
    def add(s,k,t,x,g=1.,pan=0.):
        b=s.bus(k); i=int(t*SR)
        if x.ndim==1: x=np.stack([x*min(1,1-pan),x*min(1,1+pan)],1)
        if i<0: x=x[-i:]; i=0
        m=min(len(x),s.n-i)
        if m>0: b[i:i+m]+=x[:m]*g
def midi(notes,prog,path):
    """notes [(t,dur,pitch,vel)] en secondes -> wav fluidsynth stéréo"""
    ev=[]
    for t,d,m,v in notes: ev+=[(int(t*1000),1,m,v),(int((t+d)*1000),0,m,0)]
    ev.sort(); out=bytearray(); last=0
    def vl(x):
        r=[x&127]; x>>=7
        while x: r.insert(0,(x&127)|128); x>>=7
        return bytes(r)
    out+=b'\0\xff\x51\x03'+(500000).to_bytes(3,'big')+b'\0'+bytes([0xC0,prog])
    for t,on,m,v in ev: out+=vl(t-last)+bytes([0x90,int(m),int(v) if on else 0]); last=t
    out+=b'\0\xff\x2f\0'
    open(path+'.mid','wb').write(b'MThd'+struct.pack('>IHHH',6,0,1,500)+b'MTrk'+struct.pack('>I',len(out))+out)
    subprocess.run(['fluidsynth','-ni','-q','-g','0.6','-R','0','-C','0','-r',str(SR),'-F',path+'.wav',SF,path+'.mid'],check=True,capture_output=True)
    x=wavfile.read(path+'.wav')[1].astype(float)/32768
    os.remove(path+'.mid');os.remove(path+'.wav'); return x
def main(name):
    S=SONGS[name]; bt=S['beats']; st=S['style']; LEAD=1.6
    # carte des tempos
    beats=[];levels=[];secs=[]; t=LEAD; mels=[];chords=[]
    for li,seq in enumerate(S['lv']):
        spb=60/S['bpm'][li]; levels.append(dict(t=t,name=NAMES[li],bpm=S['bpm'][li]))
        for pi,ph in enumerate(seq):
            m,_=mel(S['ph'][ph][0]); c=ch(S['ph'][ph][1]); L=sum(x[3] for x in c); tr=S['tr'][li]
            secs.append(dict(t=t,L=L,li=li,pi=pi,np=len(seq),spb=spb))
            mels.append([(b,q+tr,d) for b,q,d in m]); chords.append([(b,r+tr,mi,d) for b,r,mi,d in c])
            for k in range(int(L)): beats.append((t+k*spb,li,k))
            t+=L*spb
    END=t; T=END+3.0; M=Mix(T); kicks=[]
    # ---- mélodie (échantillons d'orchestre + synthé)
    tracks={}
    for s,ml in zip(secs,mels):
        li,sp=s['li'],s['spb']; oc=12*S['oc'][li]
        for prog,g in S['lead'][li]:
            for b,q,d in ml:
                acc=1.12 if b%bt==0 else 1
                tracks.setdefault(prog,[]).append((s['t']+b*sp,d*sp*.92,q+oc,min(127,105*g*acc)))
                if prog in(61,56,48) and li>=3: tracks[prog].append((s['t']+b*sp,d*sp*.92,q+oc-12,80*g))
        for b,q,d in ml:
            tt=s['t']+b*sp
            if st in('house','trance','pop','epic','dnb') and li>=1:
                g=[0,.10,.15,.19,.22][li]*(1.25 if st=='trance' else 1)
                M.add('syn',tt,supersaw(q+oc+(12 if st in('pop',) else 0),d*sp*.95,2600+1300*li),g)
            if st=='phonk': M.add('syn',tt,cowbell(q+(0 if li<4 else 0),max(.22,min(.5,d*sp))),[.13,.2,.24,.26,.28][li],.15*(-1)**int(b*2))
    # ---- accords / basse
    pad=[];piz=[]
    for s,cs in zip(secs,chords):
        li,sp=s['li'],s['spb']
        for b,r,mi,d in cs:
            tri=[r+24,r+24+(3 if mi else 4),r+31]; t0=s['t']+b*sp
            for q in tri: pad.append((t0,d*sp*.98,q,52+7*li))
            for k in range(int(d*2)):
                tt=t0+k*.5*sp; on=k%2==0; low=r if r>=38 else r+12; low-=0 if st!='phonk' else 0
                if st=='epic':
                    q=low+(0 if (k//2)%2==0 else 7); 
                    if li<2:
                        if on: piz.append((tt,.3*sp,q,100))
                    M.add('bass',tt,filt(supersaw(q,.46*sp,500+400*li,3,.2,.5),220+260*li+900*(li>2),'low'),[.0,.35,.5,.55,.6][li] if (on or li>=2) else 0)
                elif st in('house','trance'):
                    if li==0: 
                        if on: M.add('bass',tt,sub(low,.4*sp),.36)
                    elif not on or st=='trance':
                        M.add('bass',tt,supersaw(low,.45*sp,900+350*li,3,.15,.5),.62 if not on else .3); M.add('bass',tt,sub(low,.42*sp),.34)
                elif st=='pop':
                    q=low+(0 if k%4 in(0,3) else (12 if k%2 else 7)); M.add('bass',tt,supersaw(q,.42*sp,700+250*li,3,.12,.35),.5); M.add('bass',tt,sub(low,.4*sp),.3)
                elif st=='phonk':
                    if k%4 in(0,3) or (li>=3 and k%2==1): M.add('bass',tt,sub(low-(0),.9*sp,2.5+li*1.2,True),.52)
                elif st=='dnb':
                    if on or li>=2: M.add('bass',tt,filt(supersaw(low,.44*sp,700+300*li,3,.2,.6),500+260*li,'low'),.6 if on else .42); M.add('bass',tt,sub(low,.4*sp),.28)
                # contretemps d'accords
                if not on and li>=1 and st in('house','pop','trance'):
                    for q in tri: M.add('stab',tt,supersaw(q+12,.2*sp,2500+800*li,3,.08,0),.07+.012*li)
                if st=='trance' and li>=2:
                    for h in(0,.25): M.add('stab',tt+h*sp,supersaw(tri[(k+int(h*4))%3]+12,.2*sp,3000,3,.06,0),.09)
    tracks['pad']=pad; tracks['piz']=piz
    # ---- batterie
    K,C,SN,H,HO=kick(),clap(),snare(),hat(),hat(True); crash=filt(rng.normal(0,1,int(1.6*SR)),4500,'high')*np.exp(-np.arange(int(1.6*SR))/SR*2.6)
    fills=[]
    for s in secs:
        li,sp,L=s['li'],s['spb'],int(s['L']); last=s['pi']==s['np']-1
        for k in range(L):
            tt=s['t']+k*sp; fill=last and k>=L-(4 if bt==4 else 3) and li<4
            if k%bt==0 and k==0: M.add('hats',tt,crash,.22)
            soft=(li==0 and st in('epic','dnb') and s['pi']==0)
            if fill:
                nn=[1,2,2,4][min(3,k-(L-4))] if bt==4 else [1,2,4][k-(L-3)]
                for j in range(nn): M.add('drums',tt+j*sp/nn,SN,.34+.12*(k-(L-4))/3+.03*j)
                if k<L-1: M.add('drums',tt,K,.8); kicks.append(tt)
                continue
            if st=='phonk':
                pat=[0,2.5] if k%4==0 else ([] if k%4 else [])
                if k%4==0: 
                    for o in ([0,1.5,2.5] if li else [0,2.5]): M.add('drums',tt+o*sp,K,.95); kicks.append(tt+o*sp)
                if k%2==1: M.add('drums',tt,C,.62); M.add('drums',tt,SN,.3)
                for j in range(4 if li>=2 else 2): M.add('hats',tt+j*sp/(4 if li>=2 else 2),H,.16+.05*(j%2))
                if li>=3: M.add('drums',tt,K,.55); kicks.append(tt)
            elif st=='dnb':
                if not soft: M.add('drums',tt,K,.9 if k%3==0 else .72); kicks.append(tt)
                if k%3==2: M.add('drums',tt,SN,.45+.05*li)
                if li>=2 and k%3==1: M.add('drums',tt+.5*sp,SN,.2)
                for j in range(2): M.add('hats',tt+j*sp/2,H,.14+.08*j)
            else:
                if soft: 
                    M.add('hats',tt+.5*sp,H,.12)
                else:
                    M.add('drums',tt,K,.95); kicks.append(tt)
                    if k%2==1: M.add('drums',tt,C,.5+.04*li)
                    M.add('hats',tt+.5*sp,HO,.17+.02*li)
                    if li>=2:
                        for j in(.25,.75): M.add('hats',tt+j*sp,H,.12)
    # ---- transitions : riser + impact
    for lv in levels[1:]:
        n=int(1.7*SR);tn=np.arange(n)/n; x=filt(rng.normal(0,1,n),[600,9000],'band')*tn**2.6; x+=.35*np.sin(2*np.pi*np.cumsum(200+1100*tn**2)/SR)*tn**2
        M.add('fx',lv['t']-1.7,x*.36); nb=int(1.2*SR);tb=np.arange(nb)/SR
        M.add('fx',lv['t'],np.sin(2*np.pi*np.cumsum(38+70*np.exp(-tb*9))/SR)*np.exp(-tb*3)*.6)
    # compte à rebours
    sp=60/S['bpm'][0]
    for k in range(1,min(4,int((LEAD-.05)/sp)+1)): M.add('drums',LEAD-k*sp,C,.35)
    # accord final
    r=chords[-1][-1][1]; mi=chords[0][0][2]; r=chords[0][0][1]
    if r<38: r+=12
    fin=[r,r+12,r+19,r+24,r+24+(3 if mi else 4),r+31,r+36]
    for prog in(48,61): tracks.setdefault(prog,[]).extend([(END,1.3,q,112) for q in fin])
    M.add('drums',END,K,1.1);M.add('hats',END,crash,.4);M.add('syn',END,supersaw(r+36,1.1,6000,5,.5,.2),.2);M.add('bass',END,sub(r,1.2,2.),.5); kicks.append(END)
    # ---------------------------------------------------------- partition de taps
    notes=[]; side=0; sweep=0; NL=S['lanes']
    def nxt():
        nonlocal side,sweep
        if NL==2: side^=1; return side
        seq=[0,1,2,1] if (sweep//8)%2==0 else [0,1,2]; v=seq[sweep%len(seq)]; sweep+=1; return v
    side=1; busy=[-9]*NL
    for s,ml in zip(secs,mels):
        li,sp,L=s['li'],s['spb'],s['L']; g=[1,1,.5,.5,.5][li]
        on={round(b*4)/4:d for b,q,d in ml}; last=s['pi']==s['np']-1
        b=0.
        while b<L-1e-6:
            tt=s['t']+b*sp; strong=(b%1==0); has=b in on; d=on.get(b,0)
            take = strong if g==1 else (strong or has)
            if li==0 and s['pi']==0 and bt==4 and False: take=b%2==0
            if li==2 and not strong and (int(b*2)//4)%2==0 and s['pi']==0: take=False   # montée progressive
            if s is secs[-1] and b>=L-(2 if bt==4 else 3) and not strong: take=False
            if take:
                both = (li>=2 and strong and b%(8 if bt==4 else 6)==(6 if bt==4 else 3)) or (li>=3 and strong and b%(bt*2)==bt*2-1)
                if s is secs[-1] and b>=L-2: both=True
                hold = li>=1 and strong and b%(8 if bt==4 else 6)==(0 if li!=2 else 4 if bt==4 else 0) and L-b>=3 and (li!=4 or s['pi']==0)
                free=[l for l in range(NL) if busy[l]<tt-1e-3]
                if both and len(free)==NL:
                    notes.append(dict(t=tt,l=-1,d=0,q=0))
                elif hold and len(free)==NL:
                    l=nxt(); D=(2 if li<3 else 2)*sp-.12*sp; notes.append(dict(t=tt,l=l,d=D,q=0)); busy[l]=tt+D+.02
                elif free:
                    l=nxt()
                    if l not in free: l=free[0] if NL==2 else nxt()
                    if l not in free: l=free[0]
                    # pas de mitraillage d'un seul pied pendant un HOLD
                    if NL-len(free)>=1 and not strong and NL==2: pass
                    else: notes.append(dict(t=tt,l=l,d=0,q=0))
            b+=g
    notes.append(dict(t=END,l=-1,d=0,q=0))
    # petit « toc » de semelle calé sur chaque tap
    n=int(.09*SR);tn=np.arange(n)/SR
    for a in notes:
        f=[210,250,290][max(a['l'],0)]; x=np.sin(2*np.pi*f*tn*(1+.5*np.exp(-tn*60)))*np.exp(-tn*55)+filt(rng.normal(0,1,n),2500,'high')*np.exp(-tn*120)*.35
        M.add('tap',a['t'],x,.24 if a['l']>=0 else .34,0 if a['l']<0 else (-.35+.7*a['l']/(NL-1)))
    # ---------------------------------------------------------- mixage
    for prog,nt in tracks.items():
        if not nt: continue
        x=midi(nt,{'pad':48 if st!='phonk' else 52,'piz':45}.get(prog,prog),f'{B}/_{name}_{prog}'); b=M.bus({'pad':'pad','piz':'pad'}.get(prog,'orch')); m=min(len(x),M.n); b[:m]+=x[:m]*(1.6 if prog in(9,14,10,12,114,45,6) else 1.)
    # niveaux : chaque piste est calée sur un RMS cible, section par section (la mélodie reste devant)
    TG=dict(orch=.165,syn=.085 if st!='phonk' else .15,pad=.05,bass=.115 if st!='phonk' else .15,stab=.045,drums=.15,hats=.036,fx=.045,tap=.026)
    ed=[0]+[int(l['t']*SR) for l in levels[1:]]+[M.n]
    for k,x in M.b.items():
        if k in('fx','tap','hats'): x*=TG[k]/(np.sqrt((x**2).mean())+1e-9); continue
        g=[]
        for a,b in zip(ed,ed[1:]):
            r=np.sqrt((x[a:b]**2).mean()); g.append(TG[k]/r if r>1e-4 else 1.)
        if k in('bass','drums','stab'): g=[min(v,2.2*np.median(g))*(.8+.05*i) for i,v in enumerate(g)]
        c=np.interp(np.arange(M.n),[q for a,b in zip(ed,ed[1:]) for q in(a+400,b-400)],[v for v in g for _ in(0,1)]); x*=c[:,None]
    duck=np.ones(M.n); w=int(.2*SR); shape=.38+.62*np.linspace(0,1,w)**1.4
    for k in kicks:
        i=int(k*SR); m=min(w,M.n-i)
        if m>0: duck[i:i+m]=np.minimum(duck[i:i+m],shape[:m])
    duck=duck[:,None]
    ir=rng.normal(0,1,(int(1.7*SR),2))*np.exp(-np.arange(int(1.7*SR))/SR*4.2)[:,None]; ir=filt(filt(ir,350,'high'),6500,'low'); ir/=np.sqrt((ir**2).sum(0))
    wet=lambda x:np.stack([fftconvolve(x[:,c],ir[:,c])[:M.n] for c in(0,1)],1)
    lead=M.bus('orch')+M.bus('syn'); lead=filt(lead,150,'high'); lead=lead+filt(lead,[1800,5200],'band')*.35
    mus=M.bus('pad')+M.bus('stab')
    mus=filt(mus,130,'high'); mus=mus+wet(mus)*.17
    out=(lead+wet(lead)*.16)*(.72+.28*duck)+mus*(.3+.7*duck)+M.bus('bass')*duck+M.bus('drums')+M.bus('hats')+M.bus('fx')+wet(M.bus('fx'))*.2+M.bus('tap')
    out/=np.percentile(np.abs(out),99.7); out=np.tanh(out*.95)
    wavfile.write(f'{B}/_lead_{name}.wav',SR,(lead/np.abs(lead).max()*32767).astype(np.int16)) if os.environ.get('STEM') else None
    f=int(.8*SR); out[-f:]*=np.linspace(1,0,f)[:,None]**1.5
    out=out/np.abs(out).max()*.93
    wavfile.write(f'{B}/{name}.wav',SR,(out*32767).astype(np.int16))
    # ---- spectre par image (60/s) pour les décors réactifs
    mono=out.mean(1); FR=60; nf=int(T*FR); W=2048; ed=np.geomspace(45,11000,17); fr=np.fft.rfftfreq(W,1/SR); sp_=np.zeros((nf,16)); win=np.hanning(W); pad_=np.pad(mono,(W//2,W))
    for i in range(nf):
        a=np.abs(np.fft.rfft(pad_[int(i*SR/FR):int(i*SR/FR)+W]*win))
        sp_[i]=[np.sqrt((a[(fr>=ed[j])&(fr<ed[j+1])]**2).mean()) if ((fr>=ed[j])&(fr<ed[j+1])).any() else 0 for j in range(16)]
    sp_/=np.percentile(sp_,97,axis=0)+1e-9; sp_=np.clip(sp_,0,1.2)
    for i in range(1,nf): sp_[i]=np.maximum(sp_[i],sp_[i-1]*.86)
    json.dump(dict(name=name,dur=T,end=END,lanes=NL,beatsPerBar=bt,levels=levels,beats=[[round(a,4),b,c] for a,b,c in beats],
        notes=[dict(t=round(a['t'],4),l=a['l'],d=round(a['d'],4)) for a in notes],spec=np.round(sp_,2).tolist()),open(f'{B}/{name}.json','w'))
    gaps=np.diff([a['t'] for a in notes]); print(name,'durée %.1f'%T,'taps',len(notes),'gap min %.3f'%gaps.min(),'rms',round(float(np.sqrt((out**2).mean())),3),{k:round(float(np.sqrt((v**2).mean())),3) for k,v in M.b.items()})
if __name__=='__main__': main(sys.argv[1])
