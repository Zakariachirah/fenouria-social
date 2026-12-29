"""Musique du reel : instruments réels du domaine public (VSCO 2 CE et Sonic Pi, licence CC0)."""
import numpy as np,soundfile as sf,glob,re,sys
from scipy.signal import butter,sosfilt,resample_poly,fftconvolve
R=48000;D=20.0;N=int(D*R);V='/home/claude/fen/sons/vs/';P='/home/claude/fen/sons/sp/etc/samples/'
rng=np.random.default_rng(11);C={}
def filt(x,k,fc):return sosfilt(butter(2,fc,k,fs=R,output='sos'),x,axis=0)
def load(p):
    if p in C:return C[p]
    x,r=sf.read(p,always_2d=True);x=np.repeat(x,2,1) if x.shape[1]==1 else x[:,:2]
    if r!=R:x=resample_poly(x,R,r,axis=0)
    a=abs(x).max(1);x=x[max(0,np.argmax(a>.06*a.max())-int(.002*R)):];x=x/abs(x).max();C[p]=x;return x
def S(n):return P+n+'.flac'
def G(pat):
    l=sorted(glob.glob(V+pat));assert l,pat;return l
def f0(x):
    y=x[int(.03*R):int(.03*R)+16384].mean(1);y=y-y.mean();F=np.fft.rfft(y*np.hanning(len(y)),65536);ac=np.fft.irfft(abs(F)**2)
    lo,hi=int(R/1600),int(R/35);d=ac[lo:hi];pk=[i for i in range(1,len(d)-1) if d[i]>d[i-1] and d[i]>=d[i+1] and d[i]>.86*d.max()];return R/(lo+(pk[0] if pk else int(np.argmax(d))))
class Inst:
    def __init__(s,pat):
        s.z={}
        for p in G(pat):
            n=re.search(r'_([A-G]#?)(\d)',p.split('/')[-1])
            if not n:continue
            m=(int(n[2])+(1 if 'Harp' in pat else 2))*12+['C','C#','D','D#','E','F','F#','G','G#','A','A#','B'].index(n[1]);s.e=getattr(s,'e',[])+[round(12*np.log2(f0(load(p))/440)+69-m,1)]
            s.z.setdefault(m,[]).append(p)
        print(pat[:34],sorted(s.z),'écart médian',np.median(s.e))
    def __call__(s,m,d=None):
        k=min(s.z,key=lambda z:abs(z-m));x=load(s.z[k][rng.integers(len(s.z[k]))]);q=2**((m-k)/12)
        if k!=m:i=np.arange(0,len(x)-1,q);j=i.astype(int);w=(i-j)[:,None];x=x[j]*(1-w)+x[j+1]*w
        if d:n=min(len(x),int(d*R));x=x[:n].copy();r=min(n,int(.05*R));x[-r:]*=np.linspace(1,0,r)[:,None]
        return x
B={}
def add(b,t,x,g=1.,pan=0.,h=.004):
    M=B.setdefault(b,np.zeros((N,2)));t=max(0,t+(rng.normal()*h if t>.02 else 0));i=int(t*R);x=x[:max(0,N-i)]*g*(1+rng.normal()*.05)
    M[i:i+len(x)]+=x*np.array([1-max(0,pan),1+min(0,pan)])
def pick(pat):l=G(pat);return load(l[rng.integers(len(l))])
def cut(x,d):n=min(len(x),int(d*R));y=x[:n].copy();y[-n//3:]*=np.linspace(1,0,len(y[-n//3:]))[:,None]**2;return y
def rev(x,d):return cut(x,d)[::-1]
def room(x,d,lp):t=np.arange(int(d*R))/R;ir=filt(filt(rng.normal(size=(len(t),2)),'low',lp),'high',250)*np.exp(-6.9*t/d)[:,None];return fftconvolve(x,ir/np.sqrt((ir**2).sum(0)),axes=0)[:N]
HAND='VSCO 1 Percussion/drums/other/ethnic/giant/hand/EthnicLargeHand_hit_';OP='VSCO 1 Percussion/drums/other/ethnic/congo/open/ethnic';W='VSCO 1 Percussion/varWood/';ME='VSCO 1 Percussion/varMetal/various/'
kicks=[];CUTS=[0,4,8,12,16]
def kick(t,g=1,n='bd_haus'):add('kick',t,load(S(n)),g,h=0);kicks.append(t)
def clap(t,g=1):
    for q in(0,.011,.022):add('clap',t+q,cut(pick(W+'slapstick_quiet*'),.16),g*.5,rng.uniform(-.4,.4),.002)
    add('clap',t,cut(load(S('perc_snap')),.2),g*.35)
def qraq(t,g):   # crotales : claquement bois et métal superposés
    add('qraq',t,cut(pick(W+'wood_click_f*'),.07),g*.7,-.3,.003);add('qraq',t+.002,cut(load(S('hat_metal')),.09),g*.55,.3,.003);add('qraq',t+.012,cut(pick(ME+'cabasa_[1-6]*'),.08),g*.35,.1,.003)
def shutter():
    add('fx',9.02,cut(load(V+W+'wood_click3_loud.wav'),.05),.9);add('fx',9.08,cut(load(V+W+'claves_ff.wav'),.03),.5);add('fx',9.1,cut(load(S('perc_door')),.09),.6)
def impact(t,g=1):add('imp',t,load(G('Percussion/BDrumNewhit_v7*')[0]),g,h=0)
def swell(t,d,g=1):add('fx',t-d,rev(load(G('Percussion/cymbal-crash1_mf*')[0]),d),g,h=0)
def finish(name,lv,wet,duck):
    env=np.ones(N)
    for k in kicks:i=int(k*R);n=min(N-i,int(.22*R));env[i:i+n]=np.minimum(env[i:i+n],1-duck+duck*np.linspace(0,1,n)**1.5)
    out=np.zeros((N,2));snd=np.zeros((N,2))
    for b,x in B.items():
        a=abs(x).mean(1);act=x[a>.003]
        x=x/(np.sqrt((act**2).mean())+1e-9)*10**(lv[b]/20)
        if b not in('kick','imp','bass'):x=filt(x,'high',140)
        if b in('bass','strings','lead','low'):x=x*env[:,None]
        out+=x;snd+=x*wet.get(b,0)
    out+=room(snd,1.3,6500);mono=filt(out,'low',130).mean(1,keepdims=True);out=filt(out,'high',130)+mono
    out=filt(out,'high',32);out/=np.percentile(abs(out),99.93);out=np.tanh(out*.95);out[-int(.35*R):]*=np.linspace(1,0,int(.35*R))[:,None]
    sf.write(name,out/abs(out).max()*.9,R)
    F=abs(np.fft.rfft(out.mean(1)))**2;fr=np.fft.rfftfreq(N,1/R);e=[F[(fr>=a)&(fr<b)].sum() for a,b in((30,120),(120,400),(400,2000),(2000,6000),(6000,16000))]
    print(name,'graves→aigus dB',[round(10*np.log10(v/max(e)),1) for v in e]);B.clear();kicks.clear()

def commun():
    for t,g in((0,1.1),(4,1.1),(8,.9),(12,.9),(16,1.2)):impact(t,g)
    swell(4,.9,1);swell(8,.6,.5);swell(12,.6,.5);swell(16,1,1)
    add('fx',16,load(G('Percussion/cymbal-crash1_mf*')[1]),.5,h=0)
def gnawa():
    bass=Inst('Strings/Solo Contrabass/Pizz/*');lead=Inst('Strings/Harp/*');st=Inst('Strings/Cello Section/susvib/*v3*')
    commun();tr=(0,.37,.67)
    def beat(t,g=1):
        for q,a in zip(tr,(1,.5,.75)):qraq(t+q*.5,g*a)
    kick(0);bars=[[(0,33),(.67,45),(1,43),(1.37,45),(1.67,40)],[(0,33),(.37,33),(.67,40),(1,38),(1.67,36)],[(0,33),(.67,45),(1,48),(1.37,45),(1.67,43)],[(0,38),(.67,38),(1,40),(1.37,43),(1.67,40)]]
    mel=[[(1.37,69),(1.67,72)],[(.67,76),(1,74),(1.37,72)],[(1.37,69),(1.67,67)],[(.37,74),(.67,76)],[(.67,81),(1,79),(1.37,76),(1.67,74)],[(.37,72),(1,69)]]
    for k in range(4):
        for q,m in bars[k]:add('bass',k+q*.5,bass(m,.4),1)
        for q in(0,.5):beat(k+q,.55+.1*k)
        for q,p,g in((0,'Low',.8),(.67,'High',.6),(1.37,'Low',.5),(1.67,'High',.8)):add('drum',k+q*.5,pick(OP+p+'*_f_*'),g,-.3 if p=='Low' else .3)
    for q in np.arange(3.5,3.95,.0625):add('drum',q,pick(OP+'High*_f_*'),.3+(q-3.5))
    for k in range(12):
        s=4+k
        for q in(0,.5):kick(s+q);beat(s+q);add('hat',s+q+.25,cut(load(S('drum_cymbal_open')),.16),.6,.15)
        clap(s+.5)
        for q,m in bars[k%4]:add('bass',s+q*.5,bass(m,.36),1 if q in(0,1) else .8)
        for q,m in mel[k%6]:
            if k%4==3 and q>1:continue
            add('lead',s+q*.5,lead(m,.9),.8,.25);add('lead',s+q*.5+.005,lead(m-12,.9),.5,-.25)
        for q,p,g in((0,'Low',.9),(.37,'High',.5),(.67,'High',.7),(1.37,'Low',.6),(1.67,'High',.9)):add('drum',s+q*.5,pick(OP+p+'*_f_*'),g,-.3 if p=='Low' else .3)
        if k%4==3:
            for q in np.arange(.5,.95,.125):add('drum',s+q,pick(HAND+'f_*'),.7)
    for t,ms in((12,(45,52)),(14,(50,57)),(16,(45,52,57))):
        for m in ms:add('strings',t,st(m,2),.6,(m-51)/12)
    for q,m in((0,69),(.67,72),(1,76),(2,74),(2.67,72),(3,69)):add('lead',16+q*.5,lead(m,1.2),.9,.1)
    for q in range(4):beat(16+q*.5,.6)
    kick(16,1.1);clap(16)
    for q,m in((0,33),(.67,45),(1,43),(2,40),(2.67,43),(3,45)):add('bass',16+q*.5,bass(m,.5),.9)
    kick(18,1);clap(18,.8);qraq(18,1);add('bass',18,bass(33,1.8),1.1)
    for m in(57,64,69,76):add('lead',18+(m-57)*.004,lead(m,2),.8,(m-66)/14)
    finish('/tmp/gnawa.wav',dict(kick=-9,bass=-13,clap=-20,qraq=-21,hat=-27,drum=-19,lead=-17,strings=-24,imp=-16,fx=-23),dict(clap=.25,qraq=.12,drum=.22,lead=.35,strings=.3,imp=.2,fx=.3,hat=.08),.5)
def cordes():
    ce=Inst('Strings/Cello Section/spic/*');vi=Inst('Strings/Violin Section/Spic/*');st=Inst('Strings/Cello Section/susvib/*v3*');vs=Inst('Strings/Violin Section/susVib/*');commun()
    def sub(t,m,d,g=1):
        q=np.arange(int(d*R))/R;x=np.sin(2*np.pi*440*2**((m-69)/12)*q+.6*np.exp(-q*30));x=np.tanh(1.8*x)*np.minimum(1,q*200)*np.minimum(1,(d-q)*25);add('bass',t,np.stack([x,x],1),g,h=0)
    pr=[(38,(62,65,69,74)),(34,(62,65,70,74)),(41,(60,65,69,72)),(36,(60,64,67,72))];pt=(0,2,1,3,2,1,3,2)
    for k in range(16):
        b,c=pr[k%4];s=k;plein=k>=4
        for q in range(8):
            if not plein and q%2 and k<2:continue
            add('strings',s+q*.125,vi(c[pt[q]]),1 if q%3==0 else .55,.35);add('low',s+q*.125,ce(c[pt[(q+3)%8]]-12),1 if q%3==0 else .5,-.35)
        sub(s,b,.34);kick(s,1,'bd_fat')
        if not plein:
            if k>1:clap(s+.5,.7)
            continue
        kick(s+.375,.8,'bd_fat');k%2 and kick(s+.875,.7,'bd_fat');sub(s+.375,b,.3,.9);sub(s+.75,b+(12 if k%2 else 7),.2,.7)
        add('clap',s+.5,cut(load(S('drum_snare_hard')),.3),.9);clap(s+.5,.9)
        for q in [0,.125,.25,.375,.5,.625,.75,.875]+([.6875,.8125,.9375] if k%2==0 else [.79,.833,.9167,.958]):add('hat',s+q,cut(load(S('drum_cymbal_closed')),.05),.7 if q%.25==0 else .4,.25)
        add('drum',s+.25,pick(HAND+'f_*'),.7,-.3);add('drum',s+.8125,pick(HAND+'f_*'),.8,.3)
    for i in range(5):add('clap',3.55+i*.0833,cut(load(S('drum_snare_hard')),.15),.3+i*.14)
    for m,v in((38,st),(50,st),(57,st),(62,vs),(65,vs),(69,vs)):add('strings',16,v(m,2.05),.8,(m-54)/22)
    sub(16,34,.9);sub(17,36,.9);kick(16,1,'bd_fat')
    for q in np.arange(17,17.9,.125):add('drum',q,pick(HAND+'f_*'),.3+(q-17)*.7)
    kick(18,1.1,'bd_fat');sub(18,38,1.5)
    for o,v in((38,ce),(50,ce),(62,vi),(69,vi),(74,vi)):add('strings',18,v(o),1.2,(o-56)/24)
    for m,v in((38,st),(50,st),(62,vs),(69,vs)):add('strings',18,v(m,1.7),.7,(m-54)/22)
    finish('/tmp/cordes.wav',dict(kick=-9,bass=-13,clap=-18,hat=-28,drum=-20,strings=-16,low=-19,imp=-16,fx=-23),dict(clap=.22,drum=.25,strings=.35,low=.3,imp=.2,fx=.3,hat=.06),.45)
gnawa();cordes()
