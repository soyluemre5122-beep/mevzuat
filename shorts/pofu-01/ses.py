"""Pofu 1: müzik, efekt ve mırıltı sesleri (sıfırdan sentez)."""
import numpy as np, subprocess, json, sys
from scipy.signal import lfilter, butter, sosfilt
SR=48000; T=41.0; N=int(T*SR); rng=np.random.default_rng(8); mus=np.zeros((N,2)); fx=np.zeros((N,2)); ses=np.zeros((N,2))
tt=lambda d: np.arange(int(d*SR))/SR
hz=lambda m: 440*2**((m-69)/12)
def ekle(b,x,t,g=1,p=0):
    i=int(t*SR); 
    if i<0: x=x[-i:]; i=0
    x=x[:max(0,N-i)]; b[i:i+len(x),0]+=x*g*np.cos((p+1)*np.pi/4)*1.414; b[i:i+len(x),1]+=x*g*np.sin((p+1)*np.pi/4)*1.414
def bant(x,a,b): return sosfilt(butter(2,[a,b],'bandpass',fs=SR,output='sos'),x)
gur=lambda d: rng.standard_normal(int(d*SR))
# çalgılar
def tel(m,d=.9,pr=.5):   # Karplus-Strong: ukulele/pizzicato
    f=hz(m); L=int(SR/f); n=int(d*SR); e=np.zeros(n); e[:L]=np.convolve(rng.uniform(-1,1,L),np.ones(5)/5,'same'); a=np.zeros(L+2); a[0]=1; a[L]=-pr*.994; a[L+1]=-(1-pr)*.994; return lfilter([1],a,e)*np.exp(-tt(d)*2.2)
def can(m,d=1.4): x=tt(d); f=hz(m); return (np.sin(2*np.pi*f*x)*np.exp(-x*3.2)+.35*np.sin(2*np.pi*f*2.76*x)*np.exp(-x*9)+.18*np.sin(2*np.pi*f*5.4*x)*np.exp(-x*16))*np.minimum(1,x/.002)
def mar(m,d=.5): x=tt(d); f=hz(m); return (np.sin(2*np.pi*f*x)*np.exp(-x*9)+.3*np.sin(2*np.pi*f*3.93*x)*np.exp(-x*26))*np.minimum(1,x/.002)
def bas(m,d=.4): x=tt(d); f=hz(m); return (np.sin(2*np.pi*f*x)+.35*np.sin(4*np.pi*f*x))*np.exp(-x*6)*np.minimum(1,x/.005)
def islik(ms,d,vib=5.5): # ms: [(t,nota)]
    x=tt(d); f=hz(np.interp(x,[a for a,_ in ms],[b for _,b in ms])); ph=2*np.pi*np.cumsum(f*(1+.008*np.sin(2*np.pi*vib*x)))/SR; return (np.sin(ph)+.05*bant(gur(d),1500,5000))*np.minimum(1,np.minimum(x/.03,(d-x)/.06))
# neşeli tema
AK=[(48,[60,64,67]),(45,[57,60,64]),(41,[57,60,65]),(43,[59,62,67])]; EZ=[[(0,79),(.5,76),(1,79),(1.5,84),(2.5,83),(3,81)],[(0,81),(.5,76),(1,72),(2,76),(3,74)],[(0,77),(.5,81),(1,84),(1.5,81),(2.5,79),(3,77)],[(0,79),(1,83),(2,86),(3,83)]]
def nese(t0,t1,q=.25,tam=True,g=1.0,bas0=0):
    b=0; Q=q*2
    while t0+b*4*Q<t1-.01:
        r,a=AK[(b+bas0)%4]; s=t0+b*4*Q
        for k in range(4):
            t=s+k*Q
            if t>=t1: break
            ekle(mus,bas(r if k%2==0 else r+7),t,.34*g)
            for u in (0,.5):
                if t+u*Q<t1:
                    for j,m in enumerate(a): ekle(mus,tel(m+12,.5),t+u*Q+j*.009,(.16 if u else .10)*g,-.3)
            if tam:
                x=tt(.08); ekle(mus,bant(gur(.08),5000,12000)*np.exp(-x*60),t+.5*Q,.10*g,.3)
                if k%2: ekle(mus,bant(gur(.13),900,3500)*np.exp(-tt(.13)*32),t,.22*g)
        for u,m in EZ[(b+bas0)%4]:
            if s+u*Q<t1: ekle(mus,mar(m),s+u*Q,.20*g,.25); tam and ekle(mus,can(m+12,.6),s+u*Q,.035*g,.4)
        b+=1
def ninni(t0,notalar,q,g=.12):
    for i,m in enumerate(notalar):
        if m: ekle(mus,can(m,2.2),t0+i*q,g,.2*(-1)**i)
ninni(.35,[84,0,79,0,76,79,0,84,0,88],.34,.10)
for i,m in enumerate([60,64,67,72]): ekle(mus,tel(m,1.2),3.95+i*.045,.22)
nese(4.6,9.6,.26,False,.75)
for i in range(16): ekle(mus,bas(31+(i%2),.5),9.8+i*.2,.10+.012*i)     # dev geliyor
for i,m in enumerate([60,63,59,62,58,61]): ekle(mus,tel(m,.4),13.75+i*.2,.24)
ekle(mus,tel(48,1.2),16.35,.3); ekle(mus,tel(47,1.2),16.8,.3)
nese(17.55,20.35,.235,False,.9); nese(21.0,24.95,.25,True,1.0)
for i in range(11): ekle(mus,bas(28,.6),25.3+i*max(.17,.33-.016*i),.16+.012*i)
x=tt(2.4); ekle(mus,bant(sum(np.sign(np.sin(2*np.pi*hz(m)*x*(1+d))) for m in (40,46,52) for d in (0,.004)),100,1500)*(x/2.4)**2*(.6+.4*np.sin(2*np.pi*9*x)),25.3,.045)
ninni(29.9,[72],.5,.07); ninni(31.4,[76,79,84,0,83,79,76,0,81],.42,.12)
for i,(r,a) in enumerate([(48,(60,64,67)),(41,(60,65,69)),(43,(59,62,67))]):
    x=tt(1.9); [ekle(mus,np.sin(2*np.pi*hz(m)*x*(1+d))*np.sin(np.pi*x/1.9)**.8,31.4+i*1.35,.028) for m in a for d in (-.002,.002)]
nese(35.75,37.55,.22,True,1.0)
ninni(37.75,[79,76,72,0],.36,.10)
for i,m in enumerate([67,72,76,79,84]): ekle(mus,can(m,1.6),39.98+i*.06,.14); ekle(mus,tel(m-12,1.4),39.98+i*.06,.2)
# efektler
def pop(t,g=.5,f=420): x=tt(.12); ekle(fx,np.sin(2*np.pi*np.cumsum(f*(1+2.6*x/.12))/SR)*np.exp(-x*26),t,g)
def boing(t,g=.3,f=180,d=.55): x=tt(d); ekle(fx,np.sin(2*np.pi*np.cumsum(f*(1+.55*np.exp(-x*3)*np.sin(2*np.pi*13*x))*(1+.6*x))/SR)*np.exp(-x*5.5),t,g)
def vis(t,d,a,b,g,p=0): x=np.linspace(0,1,int(d*SR)); ekle(fx,bant(gur(d),a,b)*np.sin(np.pi*x)**1.4,t,g,p)
def gum(t,g,f=62,d=.4): x=tt(d); ekle(fx,(np.sin(2*np.pi*(f*x+3*(1-np.exp(-x*30))))+.3*bant(gur(d),80,600))*np.exp(-x*9),t,g)
def tin(t,g,f=2100,d=.35): x=tt(d); ekle(fx,sum(np.sin(2*np.pi*f*k*x)*np.exp(-x*z) for k,z in((1,14),(1.52,19),(2.31,26),(.43,12)))*.4,t,g,.3)
def plof(t,g):
    x=tt(.5); ekle(fx,bant(gur(.5),120,1400)*np.exp(-x*11)*(1+.7*np.sin(2*np.pi*34*x)),t,g*.8); gum(t,g*.9,58,.45); x=tt(.8); ekle(fx,sum(np.sin(2*np.pi*f*x)*np.exp(-x*z) for f,z in((1240,9),(2870,13),(4410,20))),t,g*.09)
[tin(t,.16,900,.1) for t in (.95,1.05,1.15)]; pop(1.35,.22,300); tin(3.56,.2,1500); tin(4.35,.22,1300,.5)
vis(4.6,.4,400,2500,.12); gum(5.1,.25,120,.2); boing(5.1,.10)
x=tt(1.5); ekle(fx,bant(gur(1.5),1200,3500)*(.5+.5*np.sin(2*np.pi*14*x))*np.minimum(1,(1.5-x)/.5),4.5,.05,.4); [tin(5.8+i*.12,.05,2600,.08) for i in range(4)]
x=tt(.24); ekle(fx,np.sin(2*np.pi*np.cumsum(300+2600*x)/SR)*np.sin(np.pi*x/.24),6.55,.14); boing(6.95,.22,260); pop(7.15,.3)
[gum(t,.75,48,.5) for t in (9.8,10.35,10.9)]; [tin(t+.03,.07,1100,.2) for t in (9.8,10.35,10.9)]; vis(11.1,.9,200,1200,.22); vis(12.0,1.0,300,2600,.16)
vis(13.0,.35,400,2000,.12); gum(13.35,.35,110,.25); boing(13.37,.16,200); vis(14.0,.6,200,1000,.22); vis(14.85,.17,500,4000,.3); plof(15.0,.75); vis(15.75,.5,400,2500,.16)
x=tt(.3); ekle(fx,bant(gur(.3),300,1800)*np.sin(np.pi*x/.3),15.76,.12)
[pop(t,.10,700) for t in (16.45,16.85)]; [vis(17.45+i*.24,.2,150,900,.16+.02*(i%2),.4*(-1)**i) for i in range(12)]; pop(20.36,.55,260); boing(20.42,.24,200)
[ (boing(21.0+i*.5,.05,240,.25), gum(21.0+i*.5,.12,140,.12)) for i in range(8)]; [tin(21.25+i,.04,3000,.25) for i in range(4)]
tin(25.7,.1,2400,.3); vis(25.3,1.3,150,800,.22); vis(27.35,.36,400,2600,.22); plof(27.75,.9); vis(28.9,.7,300,1800,.13)
vis(31.3,.6,200,1200,.09); [ekle(fx,bant(gur(.3),250,1100)*np.sin(np.pi*tt(.3)/.3),32.0+i*.24,.055,.4*(-1)**i) for i in range(8)]; vis(34.05,.5,300,1800,.09); pop(34.72,.25,200)
x=tt(.4); ekle(fx,np.sin(2*np.pi*np.cumsum(120+500*x/.4)/SR)*(x/.4)**2,35.3,.10); pop(35.7,.8,300); boing(35.74,.28,220); [tin(35.75+i*.05,.05,2200+i*330,.5) for i in range(6)]
[gum(t,.10,150,.1) for t in (36.35,36.55)]; vis(36.9,.3,500,2600,.1); gum(37.4,.2,120,.2); tin(39.12,.2,900,.18); gum(39.12,.2,130,.15); [tin(t,.13,1000,.09) for t in (39.42,39.5)]; vis(39.45,.5,300,1800,.14); pop(40.0,.4,380)
# Pofu'nun sesi: gırtlak kaynağı + ünlü biçimlendiricileri (söz yok, mırıltı)
UN={'a':(950,1500,3100),'e':(620,2300,3200),'i':(400,2800,3600),'o':(620,1050,3000),'u':(420,900,2900),'m':(330,1100,2600)}
def mir(t,d,per,un,g=.3,sol=.02,tit=0):   # per: [(u,Hz)], un: [(u,ünlü)]
    x=tt(d); u=x/d; f=np.interp(u,[a for a,_ in per],[b for _,b in per])*(1+.012*np.sin(2*np.pi*6*x)+tit*np.sin(2*np.pi*22*x)); ph=np.cumsum(f)/SR; k=(ph%1); s=np.where(k<.62,np.sin(np.pi*k/.62)**2,0); s=np.diff(s,prepend=0)*30+gur(d)*sol; F=np.array([[np.interp(u,[a for a,_ in un],[UN[b][j] for _,b in un])] for j in range(3)])[:,0]; y=np.zeros_like(x); B=480
    pen=np.hanning(B*2)
    for i in range(-B,len(x),B):
        a,b=max(0,i),min(len(x),i+2*B)
        if b-a<8: continue
        w=pen[a-i:b-i]*s[a:b]; o=np.zeros(b-a+1400); w=np.concatenate([w,np.zeros(1400)])
        for j,(q,bw) in enumerate(((1,90),(.6,130),(.28,190))): fr=F[j,min(len(x)-1,a)]; r=np.exp(-np.pi*bw/SR); o+=q*lfilter([1-r],[1,-2*r*np.cos(2*np.pi*fr/SR),r*r],w)
        e=min(len(y),a+len(o)); y[a:e]+=o[:e-a]
    y*=np.minimum(1,np.minimum(x/.025,(d-x)/.06)); y/=np.abs(y).max()+1e-9; ekle(ses,y,t,g)
mir(1.95,.4,[(0,300),(1,260)],[(0,'m'),(1,'m')],.13); mir(2.45,1.05,[(0,330),(.4,560),(1,250)],[(0,'m'),(.35,'a'),(.75,'a'),(1,'o')],.28,.05); mir(4.0,.22,[(0,420),(1,620)],[(0,'m'),(1,'i')],.2)
mir(5.55,.38,[(0,420),(1,760)],[(0,'o'),(1,'o')],.28); mir(6.5,.42,[(0,560),(1,860)],[(0,'a'),(1,'a')],.30); mir(7.5,.75,[(0,480),(.4,640),(1,420)],[(0,'m'),(.4,'a'),(1,'m')],.26); [mir(8.45+i*.17,.13,[(0,620-20*i),(1,500)],[(0,'i'),(1,'e')],.18) for i in range(4)]
mir(10.05,.3,[(0,520),(1,430)],[(0,'u'),(1,'u')],.2); mir(11.2,.6,[(0,500),(1,640)],[(0,'m'),(1,'i')],.2,tit=.05); mir(12.1,.75,[(0,560),(1,980)],[(0,'a'),(1,'a')],.28)
mir(13.4,.2,[(0,420),(1,300)],[(0,'u'),(1,'m')],.2); mir(14.35,.5,[(0,480),(1,700)],[(0,'o'),(1,'i')],.24,tit=.05); mir(16.9,.4,[(0,330),(1,480)],[(0,'m'),(1,'m')],.2)
mir(17.8,.5,[(0,420),(1,760)],[(0,'o'),(1,'o')],.26); mir(18.7,.9,[(0,640),(.3,900),(.6,700),(1,860)],[(0,'u'),(.3,'i'),(1,'u')],.28); mir(20.45,.5,[(0,520),(.3,860),(1,700)],[(0,'a'),(1,'a')],.3)
for i,(m,v) in enumerate([(79,'a'),(76,'e'),(79,'a'),(84,'i'),(83,'a'),(79,'e'),(81,'a')]): mir(21.1+i*.5,.3,[(0,hz(m)*.92),(.2,hz(m)),(1,hz(m)*.97)],[(0,'m'),(.25,v),(1,v)],.2)
mir(25.3,.35,[(0,520),(1,380)],[(0,'a'),(1,'m')],.2); mir(26.65,.4,[(0,520),(1,800)],[(0,'a'),(1,'i')],.26); mir(27.3,.42,[(0,480),(1,900)],[(0,'m'),(.3,'a'),(1,'a')],.32)
mir(30.0,.35,[(0,360),(1,300)],[(0,'m'),(1,'m')],.08); mir(35.75,.35,[(0,520),(1,900)],[(0,'a'),(1,'a')],.3); mir(36.15,.4,[(0,560),(1,760)],[(0,'o'),(1,'o')],.24); [mir(36.6+i*.15,.12,[(0,700-25*i),(1,560)],[(0,'i'),(1,'e')],.2) for i in range(5)]
mir(37.75,.6,[(0,320),(.4,430),(1,240)],[(0,'m'),(.4,'a'),(1,'m')],.18,.04); mir(38.5,.55,[(0,260),(1,220)],[(0,'m'),(1,'m')],.1,.05); mir(40.05,.35,[(0,430),(1,720)],[(0,'m'),(1,'i')],.24)
def oda(b,g,s=1):   # kısa yankı
    k=int(.9*SR); e=rng.standard_normal((k,2))*np.exp(-np.arange(k)/SR*7)[:,None]; e[:int(.012*SR)]=0; M=2**int(np.ceil(np.log2(N+k))); return np.stack([np.fft.irfft(np.fft.rfft(b[:,c],M)*np.fft.rfft(e[:,c],M),M)[:N] for c in (0,1)],1)*g/np.sqrt((e**2).sum(0))
env=np.convolve(np.abs(ses).max(1),np.ones(3600)/3600,'same'); du=1-.35*np.clip(env/.05,0,1)[:,None]
m=mus*.75*du+fx*.62+ses*1.0+oda(mus,.16)+oda(fx,.13)+oda(ses,.12); f=np.minimum(1,(N-np.arange(N))/(SR*.35))[:,None]; m=np.tanh(m*1.2)*f; assert np.isfinite(m).all(); m.astype(np.float32).tofile('pofu-01/build/mix.f32')
src=['-f','f32le','-ar',str(SR),'-ac','2','-i','pofu-01/build/mix.f32']
r=subprocess.run(['ffmpeg',*src,'-af','loudnorm=I=-15:TP=-1.5:LRA=14:print_format=json','-f','null','-'],capture_output=True,text=True).stderr; j=json.loads(r[r.rindex('{'):]); print(j['input_i'],j['input_tp'],j['input_lra'])
af=f"loudnorm=I=-15:TP=-1.5:LRA=14:measured_I={j['input_i']}:measured_TP={j['input_tp']}:measured_LRA={j['input_lra']}:measured_thresh={j['input_thresh']}:offset={j['target_offset']}:linear=true,aresample={SR}"
if len(sys.argv)>1: subprocess.run(['ffmpeg','-y','-v','error','-i','pofu-01/build/goruntu.mp4',*src,'-map','0:v','-map','1:a','-af',af,'-c:v','libx264','-preset','fast','-crf','19','-pix_fmt','yuv420p','-colorspace','bt709','-color_primaries','bt709','-color_trc','bt709','-c:a','aac','-b:a','192k','-shortest','-movflags','+faststart',sys.argv[1]],check=True); print('bitti')
